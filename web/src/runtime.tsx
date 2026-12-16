import { useCallback, useState } from "react";
import {
  generateId,
  useExternalStoreRuntime,
  type AppendMessage,
  type AssistantRuntime,
} from "@assistant-ui/react";
import { client, authHeaders } from "./client";
import { ApiError, streamChat } from "./sse";

// External-store chat runtime over the SSE contract (R8, D018): assistant-ui
// renders the thread; this hook owns messages, session id and per-answer meta
// (sources, trace_id) and drives POST /api/chat.

export interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  createdAt: Date;
}

export interface AssistantMeta {
  sources: { url: string; title?: string }[];
  traceId?: string;
}

export interface SessionEntry {
  id: string;
  label: string;
}

const REFUSAL =
  "I can only answer from the TaxDome help documentation, and I could not find " +
  "a grounded answer for this question. Try rephrasing, or check help.taxdome.com.";

export interface ChatSession {
  runtime: AssistantRuntime;
  meta: Record<string, AssistantMeta>;
  newSession: () => void;
  sendFeedback: (traceId: string, comment: string) => Promise<boolean>;
  sessions: SessionEntry[];
  sessionId: string | null;
  selectSession: (id: string) => Promise<void>;
}

export function useChatSession(token: string, onUnauthorized: () => void): ChatSession {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [meta, setMeta] = useState<Record<string, AssistantMeta>>({});
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [sessions, setSessions] = useState<SessionEntry[]>([]);
  const [isRunning, setIsRunning] = useState(false);

  const patchAssistant = useCallback((id: string, patch: (text: string) => string) => {
    setMessages((prev) =>
      prev.map((m) => (m.id === id ? { ...m, content: patch(m.content) } : m)),
    );
  }, []);

  const onNew = useCallback(
    async (message: AppendMessage) => {
      const text = message.content
        .filter((p) => p.type === "text")
        .map((p) => p.text)
        .join("\n")
        .trim();
      if (!text || isRunning) return;
      const userId = generateId();
      const asstId = generateId();
      const now = new Date();
      setMessages((prev) => [
        ...prev,
        { id: userId, role: "user", content: text, createdAt: now },
        { id: asstId, role: "assistant", content: "", createdAt: now },
      ]);
      setMeta((prev) => ({ ...prev, [asstId]: { sources: [] } }));
      setIsRunning(true);
      try {
        await streamChat(token, text, sessionId, (e) => {
          switch (e.event) {
            case "sources":
              setMeta((prev) => ({
                ...prev,
                [asstId]: {
                  ...prev[asstId],
                  sources: e.data.urls.map((url) => ({ url })),
                },
              }));
              break;
            case "token":
              patchAssistant(asstId, (t) => t + e.data.text);
              break;
            case "abstention":
              patchAssistant(asstId, () => REFUSAL);
              break;
            case "error":
              // post-done store_write_failed: the answer was delivered, keep it.
              patchAssistant(asstId, (t) =>
                t ? t : `Something went wrong (${e.data.code}). Please try again.`,
              );
              break;
            case "done":
              setSessionId(e.data.session_id);
              setSessions((prev) =>
                prev.some((s) => s.id === e.data.session_id)
                  ? prev
                  : [...prev, { id: e.data.session_id, label: text }],
              );
              setMeta((prev) => ({
                ...prev,
                [asstId]: {
                  sources:
                    e.data.citations.length > 0
                      ? e.data.citations.map((c) => ({ url: c.url, title: c.title }))
                      : (prev[asstId]?.sources ?? []),
                  traceId: e.data.trace_id,
                },
              }));
              if (e.data.abstained) patchAssistant(asstId, (t) => t || REFUSAL);
              break;
          }
        });
      } catch (err) {
        if (err instanceof ApiError && err.status === 401) {
          onUnauthorized();
          return;
        }
        patchAssistant(asstId, (t) => t || "Something went wrong. Please try again.");
      } finally {
        setIsRunning(false);
      }
    },
    [token, sessionId, isRunning, onUnauthorized, patchAssistant],
  );

  const runtime = useExternalStoreRuntime<ChatMessage>({
    messages,
    isRunning,
    onNew,
    setMessages: (msgs) => setMessages([...msgs]),
    convertMessage: (m) => ({
      id: m.id,
      role: m.role,
      content: m.content,
      createdAt: m.createdAt,
    }),
  });

  const newSession = useCallback(() => {
    setMessages([]);
    setMeta({});
    setSessionId(null);
  }, []);

  // Reload a past session via the agent-scoped GET (R4.S1). Reloaded turns
  // carry no sources/trace_id, so feedback controls stay hidden for them.
  const selectSession = useCallback(
    async (id: string) => {
      if (isRunning || id === sessionId) return;
      try {
        const { data, response } = await client.GET("/api/sessions/{session_id}", {
          params: { path: { session_id: id } },
          headers: authHeaders(token),
        });
        if (response.status === 401) {
          onUnauthorized();
          return;
        }
        if (!response.ok || !data) return;
        const msgs: ChatMessage[] = [];
        for (const t of data.turns ?? []) {
          const createdAt = new Date(t.created_at);
          msgs.push({ id: `${t.id}-q`, role: "user", content: t.question_sanitized, createdAt });
          msgs.push({ id: `${t.id}-a`, role: "assistant", content: t.answer, createdAt });
        }
        setMessages(msgs);
        setMeta({});
        setSessionId(id);
      } catch {
        // Network failure: keep the current thread.
      }
    },
    [isRunning, sessionId, token, onUnauthorized],
  );

  const sendFeedback = useCallback(
    async (traceId: string, comment: string): Promise<boolean> => {
      try {
        const { response } = await client.POST("/api/feedback", {
          body: { trace_id: traceId, thumbs_down: true, comment },
          headers: authHeaders(token),
        });
        if (response.status === 401) {
          onUnauthorized();
          return false;
        }
        return response.ok;
      } catch {
        return false;
      }
    },
    [token, onUnauthorized],
  );

  return { runtime, meta, newSession, sendFeedback, sessions, sessionId, selectSession };
}