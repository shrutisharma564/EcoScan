import { useEffect, useState } from "react";
import StatCard from "../components/StatCard";
import LoadingSpinner from "../components/LoadingSpinner";
import { Award, Cloud, Shirt } from "lucide-react";
import { useAuth } from "../context/AuthContext";
import { api } from "../services/api";
import type { Badge, Dashboard, Page } from "../types";

export default function Profile({ go }: { go: (p: Page) => void }) {
  const { user, setUser } = useAuth();
  const [name, setName] = useState(user?.name ?? "");
  const [msg, setMsg] = useState("");
  const [dash, setDash] = useState<Dashboard | null>(null);
  const [badges, setBadges] = useState<Badge[]>([]);
  const [passwordMsg, setPasswordMsg] = useState("");
  const [passwordBusy, setPasswordBusy] = useState(false);
  useEffect(() => { api.dashboard().then(setDash).catch(() => {}); api.badges().then((r) => setBadges(r.badges)).catch(() => {}); }, []);
  if (!user) return <LoadingSpinner />;

  const sendPasswordLink = async () => { setPasswordMsg(""); setPasswordBusy(true); try { const r = await api.changePasswordLink(); setPasswordMsg(r.message); } catch (e) { setPasswordMsg((e as Error).message); } finally { setPasswordBusy(false); } };
  const save = async () => {
    setMsg("");
    try { const r = await api.updateName(name.trim()); setUser(r.user); setMsg("Saved."); } catch (e) { setMsg((e as Error).message); }
  };
  return (
    <>
      <h1>Profile</h1>
      <div className="two-col">
        <div className="card">
          <label>Name<input type="text" maxLength={80} value={name} onChange={(e) => setName(e.target.value)} /></label>
          <label>Email<input type="text" value={user.email} disabled /></label>
          <p className="muted small">Member since {new Date(user.created_at).toLocaleDateString()}</p>
          <button className="btn" disabled={!name.trim() || name === user.name} onClick={save}>Save name</button>
          <hr />
          <h3>Change Password</h3>
          <p className="muted small">We will send a secure password reset link to {user.email}.</p>
          <button className="btn btn-outline" disabled={passwordBusy} onClick={sendPasswordLink}>{passwordBusy ? "Sending..." : "Send password reset link"}</button>
          {passwordMsg && <div className="alert info" role="status">{passwordMsg}</div>}
          {msg && <span className="small"> {msg}</span>}
        </div>
        <div>
          {dash && <div className="stack">
            <StatCard icon={<Shirt />} label="Total scans" value={dash.total_scans} />
            <StatCard icon={<Award />} label="Reward points" value={dash.points} />
            <StatCard icon={<Cloud />} label="Potential savings" value={`${dash.total_savings_kg_co2e} kg CO₂e`} />
          </div>}
        </div>
      </div>
      <h2>Achievements &amp; badges {dash && <span className="muted small">({dash.badges_earned}/{dash.badges_total})</span>}</h2>
      <div className="grid3">{badges.map((b) => (
        <div key={b.id} className={`card badge-card ${b.earned ? "" : "locked"}`}>
          <div className="badge-icon">{b.icon}</div><strong>{b.name}</strong><p className="muted small">{b.desc}</p>
          <p className="small">{b.earned ? `Earned ${b.awarded_at ? new Date(b.awarded_at).toLocaleDateString() : ""}` : "Locked"}</p>
        </div>))}</div>
      <button className="btn btn-outline" onClick={() => go("scanner")}>Scan more clothes</button>
    </>
  );
}
