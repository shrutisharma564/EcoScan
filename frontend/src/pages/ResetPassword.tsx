import { useState } from "react";
import type { FormEvent } from "react";
import { api } from "../services/api";
import type { Page } from "../types";

export default function ResetPassword({ token, go }: { token: string; go: (p: Page) => void }) {
  const [password, setPassword] = useState("");
  const [confirm, setConfirm] = useState("");
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const submit = async (e: FormEvent) => {
    e.preventDefault(); setError(""); setMessage("");
    if (!token) return setError("Reset token is missing. Please open the latest email link.");
    if (password.length < 8) return setError("Password must be at least 8 characters.");
    if (password !== confirm) return setError("Passwords do not match.");
    setBusy(true);
    try { const r = await api.resetPassword(token, password); setMessage(r.message); setPassword(""); setConfirm(""); }
    catch (err) { setError((err as Error).message); }
    finally { setBusy(false); }
  };

  return <div className="narrow auth"><div className="card">
    <h1>Set a new password</h1>
    <p className="muted small">Choose a new password for your EcoScan account.</p>
    <form onSubmit={submit}>
      <label>New password<input type="password" required minLength={8} maxLength={72} value={password} onChange={(e) => setPassword(e.target.value)} autoComplete="new-password" /></label>
      <label>Confirm new password<input type="password" required minLength={8} maxLength={72} value={confirm} onChange={(e) => setConfirm(e.target.value)} autoComplete="new-password" /></label>
      {error && <div className="alert" role="alert">{error}</div>}
      {message && <div className="alert success" role="status">{message}</div>}
      {!message && <button className="btn full" type="submit" disabled={busy}>{busy ? "Updating..." : "Update password"}</button>}
    </form>
    {message && <p className="center"><button className="btn" onClick={() => go("login")}>Go to login</button></p>}
  </div></div>;
}
