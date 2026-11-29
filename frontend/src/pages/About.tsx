export default function About() {
  return (
    <div className="narrow">
      <h1>About EcoScan</h1>
      <div className="card"><h2>Methodology</h2>
        <p>1. Gemini AI identifies the clothing category, colour and (if visible) likely material. If unsure it returns <code>unknown</code> and you choose the material.</p>
        <p>2. The Python backend computes <code>Footprint = garment weight (kg) × emission factor (kg CO₂e/kg)</code>.</p>
        <p>3. Savings compare Scenario A (buy new: production emissions) with Scenario B (reuse your existing garment: no new production), using the same boundary.</p>
        <p>4. If no factor exists for a material, no estimate is shown.</p></div>
      <div className="card"><h2>Emission factor sources</h2>
        <p><b>Cotton, polyester, viscose</b> use garment-level cradle-to-gate values from{" "}
          <a href="https://doi.org/10.3390/su18084070" target="_blank" rel="noreferrer">Forfora et al. (2026), Sustainability 18(8):4070</a> (China scenario, per kg of shirt).</p>
        <p><b>Wool, nylon, acrylic, silk, linen</b> only have fibre-production values from{" "}
          <a href="https://doc.global-sci.org/uploads/Issue/JFBI/v11n1/111_1.pdf" target="_blank" rel="noreferrer">Moazzem et al. (2018), J. Fiber Bioeng. Inform. 11(1)</a>. These understate the real garment footprint and are flagged as such.</p></div>
      <div className="card"><h2>Limitations</h2>
        <p>Values are estimates for one production scenario and exclude use phase and end-of-life; real footprints vary by country, energy mix and supply chain. Photos cannot reliably reveal fabric composition. EcoScan is an educational tool, not a certified carbon-accounting product.</p></div>
      <div className="card"><h2>Tech stack</h2><p>React + TypeScript · Python + FastAPI · Gemini API · PostgreSQL · REST + JSON · CSS</p></div>
    </div>
  );
}
