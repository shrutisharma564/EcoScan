import { useCallback, useEffect, useState } from "react";
import LoadingSpinner from "../components/LoadingSpinner";
import { api } from "../services/api";
import type { RewardsData } from "../types";

const d = (s: string) => new Date(s).toLocaleDateString();

export default function Rewards() {
  const [data, setData] = useState<RewardsData | null>(null);
  const [msg, setMsg] = useState<{ ok: boolean; text: string } | null>(null);
  const [busy, setBusy] = useState(false);
  const load = useCallback(() => api.rewards().then(setData).catch((e) => setMsg({ ok: false, text: e.message })), []);
  useEffect(() => { load(); }, [load]);

  const act = async (fn: () => Promise<string>) => {
    if (busy) return;
    setBusy(true); setMsg(null);
    try { setMsg({ ok: true, text: await fn() }); await load(); } catch (e) { setMsg({ ok: false, text: (e as Error).message }); } finally { setBusy(false); }
  };
  const redeem = (id: string) => act(async () => { const r = await api.redeem(id); return `Redeemed "${r.redemption.title}". Sample code: ${r.redemption.code}`; });
  const use = (id: number) => act(async () => { await api.useCoupon(id); return "Coupon marked as used."; });

  if (!data) return msg ? <div className="alert">{msg.text}</div> : <LoadingSpinner />;
  return (
    <>
      <h1>Rewards</h1>
      <div className="card big-balance">Your balance: <b>{data.balance}</b> points</div>
      {msg && <div className={`alert ${msg.ok ? "success" : ""}`} role="alert">{msg.text}</div>}
      <div className="alert info">These are clearly labelled SAMPLE offers for demo purposes. Real coupons need a partner integration.</div>
      <div className="grid3">{data.offers.map((o) => (
        <div className="card" key={o.id}><h3>{o.title}</h3><p className="muted">{o.description}</p><p className="muted small">Valid for {o.valid_days} days after redeeming</p>
          <div className="row between"><b>{o.cost} pts</b><button className="btn" disabled={busy || data.balance < o.cost} onClick={() => redeem(o.id)}>Redeem</button></div></div>))}</div>
      <h2>My coupons</h2>
      {data.redemptions.length === 0 ? <div className="card muted">Nothing redeemed yet.</div> : (
        <div className="stack">{data.redemptions.map((r) => (
          <div className="card row between coupon" key={r.id}>
            <div><strong>{r.title}</strong> <span className={`status ${r.status}`}>{r.status}</span>
              <div className="small">Code <code>{r.code}</code></div>
              <div className="muted small">Redeemed {d(r.ts)} · {r.status === "used" && r.used_at ? `Used ${d(r.used_at)}` : `Expires ${d(r.expires_at)}`}</div></div>
            {r.status === "active" && <button className="btn btn-outline" disabled={busy} onClick={() => use(r.id)}>Mark as used</button>}
          </div>))}</div>)}
      <h2>Points activity</h2>
      <div className="card">{data.ledger.length === 0 ? <p className="muted">No activity yet.</p> : <ul className="plain">{data.ledger.map((l, i) => <li key={i}><b className={l.points < 0 ? "neg" : "pos"}>{l.points > 0 ? "+" : ""}{l.points}</b> {l.reason} <span className="muted small">· {d(l.ts)}</span></li>)}</ul>}</div>
    </>
  );
}
