import { useState } from "react";
import {
  AssistantRuntimeProvider,
  ComposerPrimitive,
  MessagePrimitive,
  ThreadPrimitive,
  type MessageState,
} from "@assistant-ui/react";
import { useChatSession, type AssistantMeta } from "./runtime";

// assistant-ui chat (R8): streamed answers, source links, thumbs-down +
// comment feedback, multi-turn thread, new-session control. data-testid
// attributes follow the locked e2e contract (web/e2e/chat.e2e.ts).

function MessageView({
  message,
  meta,
  onFeedback,
}: {
  message: MessageState;
  meta: AssistantMeta | undefined;
  onFeedback: (traceId: string, comment: string) => Promise<boolean>;
}) {
  const [showComment, setShowComment] = useState(false);
  const [comment, setComment] = useState("");
  const [sent, setSent] = useState(false);
  const text = message.content
    .filter((p) => p.type === "text")
    .map((p) => p.text)
    .join("");

  if (message.role === "user") {
    return (
      <MessagePrimitive.Root data-testid="message-user">
        <p>{text}</p>
      </MessagePrimitive.Root>
    );
  }
  const traceId = meta?.traceId;
  return (
    <MessagePrimitive.Root data-testid="message-assistant">
      <p>{text || "…"}</p>
      {meta && meta.sources.length > 0 && (
        <ul>
          {meta.sources.map((s) => (
            <li key={s.url}>
              <a data-testid="source-link" href={s.url} target="_blank" rel="noreferrer">
                {s.title ?? s.url}
              </a>
            </li>
          ))}
        </ul>
      )}
      {traceId && !sent && (
        <button
          type="button"
          data-testid="thumbs-down"
          aria-label="Thumbs down"
          onClick={() => setShowComment((v) => !v)}
        >
          👎
        </button>
      )}
      {traceId && showComment && !sent && (
        <div>
          <textarea
            data-testid="feedback-comment"
            value={comment}
            onChange={(e) => setComment(e.target.value)}
            placeholder="What was wrong with this answer?"
          />
          <button
            type="button"
            onClick={() => {
              void onFeedback(traceId, comment).then((ok) => {
                if (ok) setSent(true);
              });
            }}
          >
            Send feedback
          </button>
        </div>
      )}
      {sent && <span>Thanks - feedback recorded.</span>}
    </MessagePrimitive.Root>
  );
}

export function Chat({
  token,
  agentName,
  onUnauthorized,
}: {
  token: string;
  agentName: string;
  onUnauthorized: () => void;
}) {
  const { runtime, meta, newSession, sendFeedback } = useChatSession(token, onUnauthorized);
  return (
    <AssistantRuntimeProvider runtime={runtime}>
      <main>
        <header>
          <h1>TaxDome Help Q&amp;A</h1>
          <span>{agentName}</span>
          <button type="button" data-testid="new-session" onClick={newSession}>
            New session
          </button>
        </header>
        <ThreadPrimitive.Root>
          <ThreadPrimitive.Viewport data-testid="message-list">
            <ThreadPrimitive.Messages>
              {({ message }) => (
                <MessageView
                  key={message.id}
                  message={message}
                  meta={meta[message.id]}
                  onFeedback={sendFeedback}
                />
              )}
            </ThreadPrimitive.Messages>
          </ThreadPrimitive.Viewport>
          <ComposerPrimitive.Root>
            <ComposerPrimitive.Input
              data-testid="chat-input"
              placeholder="Ask about TaxDome…"
            />
            <ComposerPrimitive.Send data-testid="chat-send">Send</ComposerPrimitive.Send>
          </ComposerPrimitive.Root>
        </ThreadPrimitive.Root>
      </main>
    </AssistantRuntimeProvider>
  );
}