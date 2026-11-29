import { useEffect, useState } from "react";
import { Shirt, Cloud, TrendingDown, Award } from "lucide-react";
import StatCard from "../components/StatCard";
import ClothingCard from "../components/ClothingCard";
import LoadingSpinner from "../components/LoadingSpinner";
import BarChart from "../components/BarChart";
import { useAuth } from "../context/AuthContext";
import { api } from "../services/api";
import type { Dashboard as D, Page } from "../types";

const monthLabel = (m: string) => new Date(m + "-01T00:00:00").toLocaleString(undefined, { month: "short" });

export default function Dashboard({ go }: { go: (p: Page) => void }) {
  const { user } = useAuth();
  const [d, setD] = useState<D | null>(null);
  const [error, setError] = useState("");
  useEffect(() => { api.dashboard().then(setD).catch((e) => setError(e.message)); }, []);
  if (error) return <div className="alert">{error}</div>;
  if (!d) return <LoadingSpinner />;
  const max = Math.max(1, ...Object.values(d.category_breakdown));
  return (
    <>
      <h1>Hi {user?.name.split(" ")[0]} 👋</h1>
      <p className="muted">Your personal impact dashboard (estimates, not certified measurements).</p>
      <div className="grid4">
        <StatCard icon={<Shirt />} label="Clothes scanned" value={d.total_scans} />
        <StatCard icon={<Cloud />} label="Estimated footprint" value={`${d.total_footprint_kg_co2e} kg`} hint="CO₂e" />
        <StatCard icon={<TrendingDown />} label="Potential savings" value={`${d.total_savings_kg_co2e} kg`} hint="CO₂e by reusing" />
        <StatCard icon={<Award />} label="Reward points" value={d.points} hint={`${d.badges_earned}/${d.badges_total} badges`} />
      </div>
      {d.total_scans === 0 ? <div className="card center"><p>No scans yet.</p><button className="btn" onClick={() => go("scanner")}>Scan your first item</button></div> : (
        <>
          <div className="two-col">
            <div className="card"><h2>Monthly potential savings</h2><BarChart unit="kg CO₂e (last 6 months)" data={d.monthly.map((m) => ({ label: monthLabel(m.month), value: m.savings_kg_co2e }))} /></div>
            <div className="card"><h2>Footprint by material</h2><BarChart unit="kg CO₂e" color="var(--sage)" data={Object.entries(d.material_footprint).map(([k, v]) => ({ label: k.slice(0, 7), value: v }))} /></div>
          </div>
          <div className="two-col">
            <div className="card"><h2>Category breakdown</h2>
              {Object.entries(d.category_breakdown).map(([k, v]) => <div className="bar-row" key={k}><span>{k}</span><div className="bar"><i style={{ width: `${(v / max) * 100}%` }} /></div><b>{v}</b></div>)}
            </div>
            <div><h2>Recent scans</h2><div className="stack">{d.recent_scans.map((s) => <ClothingCard key={s.id} scan={s} />)}</div></div>
          </div>
        </>
      )}
    </>
  );
}
