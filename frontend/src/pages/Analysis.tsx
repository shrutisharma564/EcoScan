import { useState } from "react";
import LoadingSpinner from "../components/LoadingSpinner";
import { fmtRange } from "../components/ClothingCard";
import { api } from "../services/api";
import { CATEGORIES, MATERIALS } from "../types";
import type { AnalyzeResponse, CalcResponse, Page } from "../types";

export default function Analysis({ analysis, preview, go }: { analysis: AnalyzeResponse | null; preview: string | null; go: (p: Page) => void }) {
  const r = analysis?.recognition;
  const [category, setCategory] = useState(r?.category ?? "other");
  const [material, setMaterial] = useState(r && r.material !== "unknown" ? r.material : "");
  const [weight, setWeight] = useState(String(analysis?.suggested_weight_kg ?? 0.3));
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState<CalcResponse | null>(null);

  if (!analysis || !r) return <div className="card center"><p>No scan yet.</p><button className="btn" onClick={() => go("scanner")}>Go to Scanner</button></div>;

  const w = parseFloat(weight);
  const valid = material !== "" && w > 0 && w <= 20;
  const aiMaterial = r.material !== "unknown" && material === r.material;
  const sc = result?.scan;

  const submit = async () => {
    setLoading(true); setError("");
    try { setResult(await api.calculate({ category, material, weight_kg: w, material_source: aiMaterial ? "ai" : "user", color: r.color, description: r.description })); }
    catch (e) { setError((e as Error).message); } finally { setLoading(false); }
  };

  return (
    <div className="two-col">
      <div className="card">
        {preview && <img className="thumb" src={preview} alt="Scanned clothing" />}
        <h2>AI recognition</h2>
        <p>{r.description || "Clothing item detected"}</p>
        <ul className="kv">
          <li><span>Category</span><b>{r.category}</b></li><li><span>Sub-category</span><b>{r.subcategory || "—"}</b></li>
          <li><span>Colour</span><b>{r.color || "—"}</b></li><li><span>Pattern</span><b>{r.pattern || "—"}</b></li>
          <li><span>Material</span><b>{r.material}</b></li><li><span>Material confidence</span><b>{r.material_confidence}</b></li>
        </ul>
        {(r.material === "unknown" || r.material_confidence === "low") && <div className="alert info">Material could not be reliably identified from the photo. Please select it manually.</div>}
      </div>
      <div className="card">
        <h2>Confirm details</h2>
        <label>Category<select value={category} onChange={(e) => setCategory(e.target.value)}>{CATEGORIES.map((c) => <option key={c}>{c}</option>)}</select></label>
        <label>Material<select value={material} onChange={(e) => setMaterial(e.target.value)}><option value="">Select material…</option>{MATERIALS.map((m) => <option key={m}>{m}</option>)}</select></label>
        <label>Estimated garment weight (kg)<input type="number" step="0.01" min="0.01" max="20" value={weight} onChange={(e) => setWeight(e.target.value)} /></label>
        {error && <div className="alert" role="alert">{error}</div>}
        {loading ? <LoadingSpinner label="Calculating..." /> : !result && <button className="btn full" disabled={!valid} onClick={submit}>Calculate &amp; save</button>}
        {result && sc && (
          <div className="result">
            <h3>Estimated result</h3>
            <div className="big">{sc.footprint_kg_co2e} <small>kg CO₂e</small></div>
            {sc.footprint_low !== null && sc.footprint_high !== null && sc.footprint_high > sc.footprint_low && <p className="small">Literature range: {fmtRange(sc)}</p>}
            <p>Potential savings by reusing instead of buying new: <b>{sc.savings_kg_co2e} kg CO₂e</b></p>
            {sc.understates && <div className="alert info">This material only has a fibre-production factor, so the real garment footprint is higher than shown.</div>}
            <p className="muted small">Factor {sc.emission_factor} kg CO₂e/kg · {sc.boundary}</p>
            <p className="muted small">Sources: {sc.sources.map((s, i) => <span key={s.id}>{i > 0 && "; "}<a href={s.url} target="_blank" rel="noreferrer">{s.citation.split("(")[0].trim()}</a></span>)}</p>
            <div className="alert success">+{result.points_earned} points earned · balance {result.balance}</div>
            <ul className="small">{result.points_awarded.map((a) => <li key={a.activity_id}>+{a.points} {a.reason}</li>)}</ul>
            {result.new_badges.map((b) => <div className="alert success" key={b.id}>{b.icon} New badge: {b.name}</div>)}
            <h3>What you can do</h3>
            <ul className="recs">{result.recommendations.map((x) => <li key={x.action}><b>{x.action}:</b> {x.text}</li>)}</ul>
            <div className="row"><button className="btn" onClick={() => go("rewards")}>View rewards</button><button className="btn btn-outline" onClick={() => go("scanner")}>Scan another</button></div>
          </div>
        )}
      </div>
    </div>
  );
}
