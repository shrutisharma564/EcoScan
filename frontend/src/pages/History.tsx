import { useEffect, useState } from "react";
import ClothingCard from "../components/ClothingCard";
import LoadingSpinner from "../components/LoadingSpinner";
import { api } from "../services/api";
import type { Page, Scan } from "../types";

export default function History({ go }: { go: (p: Page) => void }) {
  const [scans, setScans] = useState<Scan[] | null>(null);
  const [error, setError] = useState("");
  useEffect(() => { api.history().then((r) => setScans(r.scans)).catch((e) => setError(e.message)); }, []);
  if (error) return <div className="alert">{error}</div>;
  if (!scans) return <LoadingSpinner />;
  return (
    <>
      <h1>Scan history</h1>
      {scans.length === 0 ? <div className="card center"><p>No scans yet.</p><button className="btn" onClick={() => go("scanner")}>Start scanning</button></div> :
        <div className="grid3">{scans.map((s) => <ClothingCard key={s.id} scan={s} />)}</div>}
    </>
  );
}
