import { Camera, Calculator, Gift, History as HistoryIcon, Sparkles, Leaf } from "lucide-react";
import type { Page } from "../types";

const STEPS = [
  { icon: <Camera />, t: "Upload", d: "Add a photo of your clothing item." },
  { icon: <Sparkles />, t: "Identify", d: "Gemini AI detects category, colour and likely material." },
  { icon: <Calculator />, t: "Calculate", d: "Our Python engine estimates kg CO₂e and reuse savings." },
  { icon: <Gift />, t: "Earn", d: "Collect reward points and redeem sample offers." },
];
const FEATURES = ["Clothing image scanner", "Gemini AI recognition", "Transparent carbon calculator", "CO₂ savings comparison", "Reward points system", "Scan history & dashboard"];

export default function Home({ go }: { go: (p: Page) => void }) {
  return (
    <>
      <section className="hero">
        <div className="pill"><Leaf size={14} /> AI Powered · Full Stack · Sustainability</div>
        <h1>EcoScan<br /><span>Clothing Carbon Footprint Scanner</span></h1>
        <p>Scan your clothes. Understand your impact. Choose a greener future.</p>
        <button className="btn btn-lg" onClick={() => go("scanner")}>Upload your clothing</button>
      </section>
      <h2>How it works</h2>
      <div className="grid4">{STEPS.map((s, i) => <div className="card center" key={s.t}><div className="stat-icon mx">{s.icon}</div><h3>{i + 1}. {s.t}</h3><p className="muted">{s.d}</p></div>)}</div>
      <h2>Features</h2>
      <div className="grid3">{FEATURES.map((f) => <div className="card" key={f}><HistoryIcon size={18} /> {f}</div>)}</div>
      <section className="card awareness">
        <h2>Why it matters</h2>
        <p>Clothing production emits greenhouse gases across fibre, fabric and garment manufacturing. Wearing and reusing what you already own avoids new production emissions. EcoScan shows an estimate so you can make informed choices.</p>
      </section>
    </>
  );
}
