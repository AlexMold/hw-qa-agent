import { useState } from "react";
import {
  AssistantRuntimeProvider,
  ComposerPrimitive,
  MessagePrimitive,
  ThreadPrimitive,
  type MessageState,
} from "@assistant-ui/react";
import AddIcon from "@mui/icons-material/Add";
import ThumbDownAltOutlined from "@mui/icons-material/ThumbDownAltOutlined";
import AppBar from "@mui/material/AppBar";
import Box from "@mui/material/Box";
import Button from "@mui/material/Button";
import Chip from "@mui/material/Chip";
import Divider from "@mui/material/Divider";
import IconButton from "@mui/material/IconButton";
import List from "@mui/material/List";
import ListItemButton from "@mui/material/ListItemButton";
import ListItemText from "@mui/material/ListItemText";
import ListSubheader from "@mui/material/ListSubheader";
import Paper from "@mui/material/Paper";
import TextareaAutosize from "@mui/material/TextareaAutosize";
import TextField from "@mui/material/TextField";
import Toolbar from "@mui/material/Toolbar";
import Typography from "@mui/material/Typography";
import { useChatSession, type AssistantMeta } from "./runtime";

// assistant-ui chat (R8): streamed answers, source links, thumbs-down +
// comment feedback, multi-turn thread, session sidebar + new-session control.
// MUI supplies the chrome; assistant-ui primitives keep the runtime binding
// via asChild slots. data-testid attributes follow the locked e2e contract
// (web/e2e/chat.e2e.ts).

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
        <Box sx={{ display: "flex", justifyContent: "flex-end", mb: 1.5 }}>
          <Paper
            elevation={0}
            sx={{
              bgcolor: "primary.main",
              color: "primary.contrastText",
              px: 2,
              py: 1,
              borderRadius: 2,
              maxWidth: "80%",
            }}
          >
            <Typography variant="body1" sx={{ whiteSpace: "pre-wrap" }}>
              {text}
            </Typography>
          </Paper>
        </Box>
      </MessagePrimitive.Root>
    );
  }
  const traceId = meta?.traceId;
  return (
    <MessagePrimitive.Root data-testid="message-assistant">
      <Paper
        elevation={0}
        sx={{ bgcolor: "grey.100", px: 2, py: 1.5, borderRadius: 2, mb: 1.5, maxWidth: "85%" }}
      >
        <Typography variant="body1" sx={{ whiteSpace: "pre-wrap" }}>
          {text || "…"}
        </Typography>
        {meta && meta.sources.length > 0 && (
          <Box sx={{ display: "flex", flexWrap: "wrap", gap: 1, mt: 1.5 }}>
            {meta.sources.map((s) => (
              <Chip
                key={s.url}
                component="a"
                href={s.url}
                target="_blank"
                rel="noreferrer"
                data-testid="source-link"
                label={s.title ?? s.url}
                size="small"
                variant="outlined"
                color="primary"
                clickable
              />
            ))}
          </Box>
        )}
        {traceId && !sent && (
          <IconButton
            data-testid="thumbs-down"
            aria-label="Thumbs down"
            size="small"
            onClick={() => setShowComment((v) => !v)}
            sx={{ mt: 0.5 }}
          >
            <ThumbDownAltOutlined fontSize="small" />
          </IconButton>
        )}
        {traceId && showComment && !sent && (
          <Box sx={{ mt: 1, display: "flex", flexDirection: "column", gap: 1 }}>
            <TextField
              value={comment}
              onChange={(e) => setComment(e.target.value)}
              placeholder="What was wrong with this answer?"
              multiline
              minRows={2}
              size="small"
              fullWidth
              slotProps={{ htmlInput: { "data-testid": "feedback-comment" } }}
            />
            <Button
              size="small"
              variant="outlined"
              onClick={() => {
                void onFeedback(traceId, comment).then((ok) => {
                  if (ok) setSent(true);
                });
              }}
            >
              Send feedback
            </Button>
          </Box>
        )}
        {sent && (
          <Typography variant="body2" color="text.secondary" sx={{ mt: 0.5 }}>
            Thanks - feedback recorded.
          </Typography>
        )}
      </Paper>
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
  const { runtime, meta, newSession, sendFeedback, sessions, sessionId, selectSession } =
    useChatSession(token, onUnauthorized);
  return (
    <AssistantRuntimeProvider runtime={runtime}>
      <Box sx={{ height: "100vh", display: "flex", flexDirection: "column" }}>
        <AppBar position="static" elevation={0}>
          <Toolbar>
            <Typography variant="h6" component="h1" sx={{ flexGrow: 1 }}>
              TaxDome Help Q&amp;A
            </Typography>
            <Chip
              label={agentName}
              size="small"
              variant="outlined"
              sx={{ color: "inherit", borderColor: "rgba(255, 255, 255, 0.6)" }}
            />
          </Toolbar>
        </AppBar>
        <Box sx={{ display: "flex", flexGrow: 1, minHeight: 0 }}>
          <Box
            component="aside"
            sx={{
              width: 260,
              flexShrink: 0,
              borderRight: 1,
              borderColor: "divider",
              p: 2,
              display: "flex",
              flexDirection: "column",
              gap: 1,
              overflowY: "auto",
            }}
          >
            <Button
              data-testid="new-session"
              variant="outlined"
              startIcon={<AddIcon />}
              onClick={newSession}
              fullWidth
            >
              New session
            </Button>
            <Divider />
            <List dense subheader={<ListSubheader component="div">Sessions</ListSubheader>}>
              {sessions.length === 0 && (
                <Typography variant="body2" color="text.secondary" sx={{ px: 2 }}>
                  No sessions yet
                </Typography>
              )}
              {sessions.map((s) => (
                <ListItemButton
                  key={s.id}
                  selected={s.id === sessionId}
                  onClick={() => void selectSession(s.id)}
                >
                  <ListItemText primary={s.label} slotProps={{ primary: { noWrap: true } }} />
                </ListItemButton>
              ))}
            </List>
          </Box>
          <Box
            component="main"
            sx={{ flexGrow: 1, minWidth: 0, display: "flex", flexDirection: "column", p: 2 }}
          >
            <ThreadPrimitive.Root asChild>
              <Box sx={{ display: "flex", flexDirection: "column", flexGrow: 1, minHeight: 0 }}>
                <ThreadPrimitive.Viewport asChild>
                  <Box data-testid="message-list" sx={{ flex: 1, overflowY: "auto", pr: 1 }}>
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
                  </Box>
                </ThreadPrimitive.Viewport>
                <ComposerPrimitive.Root>
                  <Box
                    sx={{
                      display: "flex",
                      gap: 1,
                      alignItems: "flex-end",
                      mt: 2,
                      p: 1,
                      border: 1,
                      borderColor: "divider",
                      borderRadius: 2,
                      bgcolor: "background.paper",
                      "&:focus-within": { borderColor: "primary.main" },
                    }}
                  >
                    <ComposerPrimitive.Input asChild>
                      <TextareaAutosize
                        data-testid="chat-input"
                        placeholder="Ask about TaxDome…"
                        minRows={1}
                        maxRows={5}
                        style={{
                          flex: 1,
                          border: 0,
                          outline: "none",
                          resize: "none",
                          font: "inherit",
                          background: "transparent",
                          padding: 8,
                        }}
                      />
                    </ComposerPrimitive.Input>
                    <ComposerPrimitive.Send asChild>
                      <Button data-testid="chat-send" variant="contained" disableElevation>
                        Send
                      </Button>
                    </ComposerPrimitive.Send>
                  </Box>
                </ComposerPrimitive.Root>
              </Box>
            </ThreadPrimitive.Root>
          </Box>
        </Box>
      </Box>
    </AssistantRuntimeProvider>
  );
}