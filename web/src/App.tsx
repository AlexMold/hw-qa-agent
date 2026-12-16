import { useState } from "react";
import CssBaseline from "@mui/material/CssBaseline";
import { ThemeProvider, createTheme } from "@mui/material/styles";
import { Chat } from "./Chat";
import { Login } from "./Login";

const theme = createTheme();

// Auth state (R8.S3): JWT in localStorage, sent as Bearer; any 401 returns
// to the login form.

const TOKEN_KEY = "taxdome_token";
const AGENT_KEY = "taxdome_agent";

export function App() {
  const [token, setToken] = useState<string | null>(() => localStorage.getItem(TOKEN_KEY));
  const [agent, setAgent] = useState<string>(() => localStorage.getItem(AGENT_KEY) ?? "");

  const login = (t: string, a: string) => {
    localStorage.setItem(TOKEN_KEY, t);
    localStorage.setItem(AGENT_KEY, a);
    setToken(t);
    setAgent(a);
  };
  const logout = () => {
    localStorage.removeItem(TOKEN_KEY);
    localStorage.removeItem(AGENT_KEY);
    setToken(null);
  };

  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      {token ? (
        <Chat token={token} agentName={agent} onUnauthorized={logout} />
      ) : (
        <Login onLogin={login} />
      )}
    </ThemeProvider>
  );
}