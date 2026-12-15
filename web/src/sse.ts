import { authHeaders } from "./client";

// SSE chat transport (proposal Data design): sources/token/abstention/error/done.
// openapi-fetch covers the typed REST routes; the stream is consumed with fetch.

export class ApiError extends Error {
  constructor(public readonly status: number) {
    super(`api_error_${status}`);
  }
}

export interface SourcesData {
  urls: string[];
}
export interface TokenData {
  text: string;
}
export interface AbstentionData {
  reason: string;
}
export interface ErrorData {
  code: string;
}
export interface DoneData {
  session_id: string;
  turn_id: string;
  answer: string;
  citations: { url: string; title: string }[];
  abstained: boolean;
  advisory?: string | null;
  trace_id?: string;
  cost?: number;
}

export type ChatEvent =
  | { event: "sources"; data: SourcesData }
  | { event: "token"; data: TokenData }
  | { event: "abstention"; data: AbstentionData }
  | { event: "error"; data: ErrorData }
  | { event: "done"; data: DoneData };

function parseBlock(block: string): ChatEvent | null {
  let event = "message";
  let data: unknown = null;
  for (const line of block.split("\n")) {
    if (line.startsWith("event:")) event = line.slice(6).trim();
    else if (line.startsWith("data:")) {
      const raw = line.slice(5).trim();
      try {
        data = JSON.parse(raw);
      } catch {
        data = raw;
      }
    }
  }
  if (data === null) return null;
  switch (event) {
    case "sources":
    case "token":
    case "abstention":
    case "error":
    case "done":
      return { event, data } as ChatEvent;
    default:
      return null;
  }
}

export async function streamChat(
  token: string,
  question: string,
  sessionId: string | null,
  onEvent: (e: ChatEvent) => void,
): Promise<void> {
  const res = await fetch("/api/chat", {
    method: "POST",
    headers: { ...authHeaders(token), "Content-Type": "application/json" },
    body: JSON.stringify({ question, session_id: sessionId ?? undefined }),
  });
  if (!res.ok) throw new ApiError(res.status);
  if (!res.body) throw new ApiError(res.status);
  const reader = res.body.getReader();
  const decoder = new TextDecoder();
  let buf = "";
  for (;;) {
    const { done, value } = await reader.read();
    if (done) break;
    buf += decoder.decode(value, { stream: true });
    let idx = buf.indexOf("\n\n");
    while (idx >= 0) {
      const block = buf.slice(0, idx);
      buf = buf.slice(idx + 2);
      const parsed = parseBlock(block);
      if (parsed) onEvent(parsed);
      idx = buf.indexOf("\n\n");
    }
  }
}