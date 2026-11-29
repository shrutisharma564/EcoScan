from sqlalchemy import func
from models import LedgerEntry, Scan, UserBadge, iso

BADGES = [
    {"id": "first_scan", "name": "First Scan", "desc": "Scan your first garment", "icon": "🌱", "check": lambda s: s["scans"] >= 1},
    {"id": "five_scans", "name": "5 Scans", "desc": "Scan 5 garments", "icon": "🌿", "check": lambda s: s["scans"] >= 5},
    {"id": "ten_scans", "name": "10 Scans", "desc": "Scan 10 garments", "icon": "🌳", "check": lambda s: s["scans"] >= 10},
    {"id": "eco_saver", "name": "Eco Saver", "desc": "Reach 20 kg CO₂e of potential reuse savings", "icon": "♻️", "check": lambda s: s["savings"] >= 20},
    {"id": "material_pro", "name": "Material Pro", "desc": "Confirm the material yourself 3 times", "icon": "🧵", "check": lambda s: s["user_materials"] >= 3},
    {"id": "points_100", "name": "100 Points", "desc": "Earn 100 points in total", "icon": "⭐", "check": lambda s: s["lifetime_points"] >= 100},
]


def _stats(db, uid):
    scans = db.query(func.count(Scan.id), func.coalesce(func.sum(Scan.savings_kg_co2e), 0)).filter(Scan.user_id == uid).one()
    mats = db.query(func.count(Scan.id)).filter(Scan.user_id == uid, Scan.material_source == "user").scalar()
    pts = db.query(func.coalesce(func.sum(LedgerEntry.points), 0)).filter(LedgerEntry.user_id == uid, LedgerEntry.points > 0).scalar()
    return {"scans": scans[0], "savings": float(scans[1]), "user_materials": mats, "lifetime_points": int(pts)}


def evaluate(db, uid):
    """Award any newly earned badges and return them."""
    have = {b.badge_id for b in db.query(UserBadge).filter(UserBadge.user_id == uid)}
    s, new = _stats(db, uid), []
    for b in BADGES:
        if b["id"] not in have and b["check"](s):
            db.add(UserBadge(user_id=uid, badge_id=b["id"]))
            new.append({k: b[k] for k in ("id", "name", "desc", "icon")})
    db.flush()
    return new


def catalog(db, uid):
    got = {b.badge_id: b.awarded_at for b in db.query(UserBadge).filter(UserBadge.user_id == uid)}
    return [{"id": b["id"], "name": b["name"], "desc": b["desc"], "icon": b["icon"],
             "earned": b["id"] in got, "awarded_at": iso(got.get(b["id"]))} for b in BADGES]
