"""Rule-based carbon calculation. AI only identifies; this module does the maths."""
import json
from pathlib import Path

_DATA = json.loads((Path(__file__).parent / "emission_factors.json").read_text("utf-8"))
MATERIALS = list(_DATA["materials"].keys())
CATEGORIES = list(_DATA["default_weights_kg"].keys())
BOUNDARIES = _DATA["_meta"]["bases"]
MAX_WEIGHT_KG = 20.0


class CarbonError(ValueError):
    pass


def get_factor(material):
    entry = _DATA["materials"].get(str(material).lower())
    if entry is None:
        raise CarbonError(f"Unsupported material: {material}")
    return entry


def resolve_sources(ids):
    return [{"id": i, **_DATA["_meta"]["sources"][i]} for i in ids if i in _DATA["_meta"]["sources"]]


def default_weight(category):
    return _DATA["default_weights_kg"].get(str(category).lower(), _DATA["default_weights_kg"]["other"])


def calculate_carbon(weight, emission_factor):
    if not isinstance(weight, (int, float)) or isinstance(weight, bool) or not 0 < weight <= MAX_WEIGHT_KG:
        raise CarbonError(f"Weight must be between 0 and {MAX_WEIGHT_KG} kg")
    if not isinstance(emission_factor, (int, float)) or isinstance(emission_factor, bool) or emission_factor <= 0:
        raise CarbonError("A valid emission factor is required")
    return round(weight * emission_factor, 3)


def calculate_savings(baseline, alternative):
    if baseline < 0 or alternative < 0:
        raise CarbonError("Emissions cannot be negative")
    return round(max(0.0, baseline - alternative), 3)


def estimate(category, material, weight):
    """Scenario A = buy a new garment (production emissions). Scenario B = reuse the existing
    garment (0 additional production emissions). Same boundary for both."""
    if str(category).lower() not in CATEGORIES:
        raise CarbonError(f"Unsupported category: {category}")
    entry = get_factor(material)
    if entry["factor"] is None:
        raise CarbonError("No emission factor available for this material. Please select a material.")
    fp = calculate_carbon(weight, entry["factor"])
    return {
        "footprint_kg_co2e": fp,
        "footprint_low": calculate_carbon(weight, entry["low"]) if entry["low"] else None,
        "footprint_high": calculate_carbon(weight, entry["high"]) if entry["high"] else None,
        "savings_kg_co2e": calculate_savings(fp, 0.0),
        "emission_factor": entry["factor"],
        "basis": entry["basis"],
        "boundary": BOUNDARIES[entry["basis"]],
        "understates": entry["basis"] == "fibre",
        "source_ids": entry["source_ids"],
    }
