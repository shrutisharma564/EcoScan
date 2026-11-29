export interface Bar { label: string; value: number }

export default function BarChart({ data, unit, color = "var(--green)" }: { data: Bar[]; unit: string; color?: string }) {
  const max = Math.max(0.0001, ...data.map((d) => d.value));
  const W = 320, H = 150, pad = 22, bw = (W - 10) / data.length;
  return (
    <div className="chart-wrap">
      <svg viewBox={`0 0 ${W} ${H + pad}`} role="img" aria-label={`Bar chart in ${unit}`}>
        {data.map((d, i) => {
          const h = (d.value / max) * (H - 18);
          return (
            <g key={d.label + i}>
              <rect x={i * bw + 8} y={H - h} width={bw - 14} height={h} rx={4} fill={color} />
              <text x={i * bw + bw / 2 + 1} y={H - h - 4} textAnchor="middle" fontSize="9" fill="#1d2b22">{d.value > 0 ? d.value : ""}</text>
              <text x={i * bw + bw / 2 + 1} y={H + 14} textAnchor="middle" fontSize="9" fill="#66746b">{d.label}</text>
            </g>
          );
        })}
      </svg>
      <div className="muted small">{unit}</div>
    </div>
  );
}
