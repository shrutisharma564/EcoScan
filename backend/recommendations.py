"""Rule-based eco recommendations (deterministic, no AI needed)."""
MATERIAL_TIPS = {
    "cotton": "Wash cold and line-dry: laundering energy is a large part of a cotton garment's life-cycle impact.",
    "polyester": "Use a microfibre-catching wash bag and wash less often to reduce microplastic shedding.",
    "nylon": "Use a microfibre-catching wash bag and wash less often to reduce microplastic shedding.",
    "acrylic": "Use a microfibre-catching wash bag and wash less often to reduce microplastic shedding.",
    "wool": "Air it out instead of washing after every wear; wool rarely needs frequent washing.",
    "viscose": "Follow the care label: viscose weakens when wet, so gentle washing helps it last longer.",
    "linen": "Linen softens with use and lasts long; avoid tumble-drying to save energy.",
    "silk": "Spot-clean or hand-wash gently to extend its life.",
}


def for_garment(category: str, material: str):
    recs = [
        {"action": "Reuse", "text": "Keep wearing it. Every extra wear spreads the production emissions over more uses."},
        {"action": "Repair", "text": "Fix loose seams, buttons or small holes before replacing the garment."},
        {"action": "Donate or resell", "text": "If it no longer fits, donate it or sell it second-hand so someone else avoids buying new."},
        {"action": "Recycle", "text": "When it is worn out, use a textile recycling drop-off instead of general waste. Blended fabrics are harder to recycle."},
    ]
    if material in MATERIAL_TIPS:
        recs.insert(1, {"action": "Care", "text": MATERIAL_TIPS[material]})
    return recs
