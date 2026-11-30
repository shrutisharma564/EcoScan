import { useState } from "react";
import type { FormEvent } from "react";
import { useAuth } from "../context/AuthContext";
import LoadingSpinner from "../components/LoadingSpinner";
import type { Page } from "../types";

export default function AuthPage({ mode, go, notice }: { mode: "login" | "signup"; go: (p: Page) => void; notice?: string }) {
  const { login, signup } = useAuth();
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const isSignup = mode === "signup";

  const submit = async (e: FormEvent) => {
    e.preventDefault();
    setError("");
    if (isSignup && password.length < 8) return setError("Password must be at least 8 characters.");
    setBusy(true);
    try { if (isSignup) await signup(name.trim(), email.trim(), password); else await login(email.trim(), password); go("dashboard"); }
    catch (err) { setError((err as Error).message); }
    finally { setBusy(false); }
  };

  return (
    <div className="narrow auth">
      <div className="card">
        <h1>{isSignup ? "Create your account" : "Welcome back"}</h1>
        {notice && <div className="alert info">{notice}</div>}
        <form onSubmit={submit}>
          {isSignup && <label>Name<input type="text" required maxLength={80} value={name} onChange={(e) => setName(e.target.value)} autoComplete="name" /></label>}
          <label>Email<input type="email" required value={email} onChange={(e) => setEmail(e.target.value)} autoComplete="email" /></label>
          <label>Password{isSignup && <span className="muted small"> (min 8 characters)</span>}
            <input type="password" required maxLength={72} value={password} onChange={(e) => setPassword(e.target.value)} autoComplete={isSignup ? "new-password" : "current-password"} /></label>
          {!isSignup && <p className="small"><button type="button" className="link" onClick={() => go("forgot-password")}>Forgot Password?</button></p>}
          {error && <div className="alert" role="alert">{error}</div>}
          {busy ? <LoadingSpinner label="Please wait..." /> : <button className="btn full" type="submit">{isSignup ? "Sign up" : "Log in"}</button>}
        </form>
        <p className="center small">{isSignup ? "Already have an account?" : "New to EcoScan?"}{" "}
          <button className="link" onClick={() => go(isSignup ? "login" : "signup")}>{isSignup ? "Log in" : "Sign up"}</button></p>
      </div>
    </div>
  );
}
