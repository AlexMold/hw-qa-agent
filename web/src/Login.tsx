import { useState, type FormEvent } from "react";
import { client } from "./client";

// Login form (R8.S3, D014): shared password + self-declared agent name;
// the JWT is stored by App and sent as Bearer on every product request.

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
    <main>
      <form data-testid="login-form" onSubmit={submit}>
        <h1>TaxDome Help Q&amp;A</h1>
        <input
          data-testid="login-password"
          type="password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          placeholder="Password"
          required
        />
        <input
          data-testid="login-agent-name"
          value={agent}
          onChange={(e) => setAgent(e.target.value)}
          placeholder="Your name"
          required
        />
        <button data-testid="login-submit" type="submit" disabled={busy}>
          Sign in
        </button>
        {error && <p role="alert">{error}</p>}
      </form>
    </main>
  );
}