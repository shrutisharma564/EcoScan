import type { ReactNode } from "react";

export default function StatCard({ icon, label, value, hint }: { icon: ReactNode; label: string; value: string | number; hint?: string }) {
  return (
    <div className="card stat">
      <div className="stat-icon">{icon}</div>
      <div><div className="stat-value">{value}</div><div className="stat-label">{label}</div>{hint && <div className="muted small">{hint}</div>}</div>
    </div>
  );
}
