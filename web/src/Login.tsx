import { useState, type FormEvent } from "react";
import Alert from "@mui/material/Alert";
import Box from "@mui/material/Box";
import Button from "@mui/material/Button";
import Paper from "@mui/material/Paper";
import TextField from "@mui/material/TextField";
import Typography from "@mui/material/Typography";
import { client } from "./client";

// Login form (R8.S3, D014): shared password + self-declared agent name;
// the JWT is stored by App and sent as Bearer on every product request.
// data-testid sits on the real <input> elements (slotProps.htmlInput) so the
// locked e2e/unit-test .fill()/fireEvent.change() contract keeps working.

export function Login({ onLogin }: { onLogin: (token: string, agent: string) => void }) {
  const [password, setPassword] = useState("");
  const [agent, setAgent] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  const submit = async (e: FormEvent) => {
    e.preventDefault();
    setBusy(true);
    setError(null);
    try {
      const { data, response } = await client.POST("/api/auth/login", {
        body: { password, agent_name: agent },
      });
      if (response.ok && data) {
        onLogin(data.token, agent);
        return;
      }
      setError("Login failed - check the password and your name.");
    } catch {
      setError("Login failed - the service is unreachable.");
    } finally {
      setBusy(false);
    }
  };

  return (
    <Box
      sx={{
        minHeight: "100vh",
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        bgcolor: "grey.100",
        p: 2,
      }}
    >
      <Paper elevation={3} sx={{ p: 4, width: "100%", maxWidth: 380 }}>
        <Box
          component="form"
          data-testid="login-form"
          onSubmit={submit}
          sx={{ display: "flex", flexDirection: "column", gap: 2.5 }}
        >
          <Typography variant="h5" component="h1" align="center">
            TaxDome Help Q&amp;A
          </Typography>
          <TextField
            label="Password"
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            required
            fullWidth
            slotProps={{ htmlInput: { "data-testid": "login-password" } }}
          />
          <TextField
            label="Your name"
            value={agent}
            onChange={(e) => setAgent(e.target.value)}
            required
            fullWidth
            slotProps={{ htmlInput: { "data-testid": "login-agent-name" } }}
          />
          <Button data-testid="login-submit" type="submit" variant="contained" disabled={busy} fullWidth>
            Sign in
          </Button>
          {error && <Alert severity="error">{error}</Alert>}
        </Box>
      </Paper>
    </Box>
  );
}