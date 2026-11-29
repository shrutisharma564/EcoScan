import type { Scan } from "../types";

export const fmtRange = (s: { footprint_kg_co2e: number; footprint_low: number | null; footprint_high: number | null }) =>
  s.footprint_low !== null && s.footprint_high !== null && s.footprint_high > s.footprint_low
    ? `${s.footprint_low}–${s.footprint_high} kg CO₂e (central ${s.footprint_kg_co2e})` : `${s.footprint_kg_co2e} kg CO₂e`;

export default function ClothingCard({ scan }: { scan: Scan }) {
  return (
    <div className="card clothing">
      <div className="row between"><strong style={{ textTransform: "capitalize" }}>{scan.category}</strong><span className="badge">{scan.footprint_kg_co2e} kg CO₂e</span></div>
      <p className="muted small">{scan.color || "—"} · {scan.material} · {scan.weight_kg} kg</p>
      <p className="small">Potential savings (reuse): <strong>{scan.savings_kg_co2e} kg CO₂e</strong></p>
      {scan.understates && <p className="small warn">Fibre-stage only: real garment footprint is higher.</p>}
      <p className="muted small">{new Date(scan.ts).toLocaleString()}</p>
    </div>
  );
}
