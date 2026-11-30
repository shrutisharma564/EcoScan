import { useState } from "react";
import type { FormEvent } from "react";
import { api } from "../services/api";
import type { Page } from "../types";

export default function ForgotPassword({ go }: { go: (p: Page) => void }) {
  const [email, setEmail] = useState("");
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const submit = async (e: FormEvent) => {
    e.preventDefault();
    setError(""); setMessage(""); setBusy(true);
    try { const r = await api.forgotPassword(email.trim()); setMessage(r.message); }
    catch (err) { setError((err as Error).message); }
    finally { setBusy(false); }
  };

  return <div className="narrow auth"><div className="card">
    <h1>Forgot Password?</h1>
    <p className="muted small">Enter the email address registered with your EcoScan account. If an account exists, we will send a reset link.</p>
    <form onSubmit={submit}>
      <label>Registered email<input type="email" required value={email} onChange={(e) => setEmail(e.target.value)} autoComplete="email" /></label>
      {error && <div className="alert" role="alert">{error}</div>}
      {message && <div className="alert success" role="status">{message}</div>}
      <button className="btn full" type="submit" disabled={busy}>{busy ? "Sending..." : "Send reset link"}</button>
    </form>
    <p className="center small"><button className="link" onClick={() => go("login")}>Back to login</button></p>
  </div></div>;
}
