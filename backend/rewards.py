import json, secrets
from datetime import timedelta
from pathlib import Path
from sqlalchemy import func
from models import LedgerEntry, Redemption, Scan, User, utcnow

OFFERS = json.loads((Path(__file__).parent / "offers.json").read_text("utf-8"))
RULES = {"first_scan": 20, "details": 10, "material": 10, "challenge": 25}
CHALLENGE_SCANS = 3


class RewardError(Exception):
    pass


def balance(db, uid):
    return int(db.query(func.coalesce(func.sum(LedgerEntry.points), 0)).filter(LedgerEntry.user_id == uid).scalar())


def _add(db, uid, activity_id, points, reason):
    if db.query(LedgerEntry.id).filter_by(user_id=uid, activity_id=activity_id).first():
        return None  # duplicate prevention
    entry = LedgerEntry(user_id=uid, activity_id=activity_id, points=points, reason=reason)
    db.add(entry)
    db.flush()
    return entry


def award_for_scan(db, uid, scan):
    out = [_add(db, uid, "first_scan", RULES["first_scan"], "First successful clothing scan"),
           _add(db, uid, f"details:{scan.id}", RULES["details"], "Completed clothing details")]
    if scan.material_source == "user":
        out.append(_add(db, uid, f"material:{scan.id}", RULES["material"], "Added verified material information"))
    count = db.query(func.count(Scan.id)).filter(Scan.user_id == uid).scalar()
    if count >= CHALLENGE_SCANS:
        out.append(_add(db, uid, "challenge:three_scans", RULES["challenge"], f"Sustainability challenge: {CHALLENGE_SCANS} scans"))
    return [e for e in out if e]


def redeem(db, uid, offer_id):
    db.query(User).filter(User.id == uid).with_for_update().one()  # serialise concurrent redemptions (PostgreSQL)
    offer = next((o for o in OFFERS if o["id"] == offer_id), None)
    if offer is None:
        raise RewardError("Offer not available")
    if balance(db, uid) < offer["cost"]:
        raise RewardError("Insufficient points")
    rec = Redemption(user_id=uid, offer_id=offer["id"], title=offer["title"], cost=offer["cost"],
                     code="ECO-" + secrets.token_hex(4).upper(), status="active",
                     expires_at=utcnow() + timedelta(days=offer.get("valid_days", 30)))
    db.add(rec)
    db.add(LedgerEntry(user_id=uid, activity_id=f"redeem:{rec.code}", points=-offer["cost"], reason=f"Redeemed: {offer['title']}"))
    db.flush()
    return rec


def mark_used(db, uid, redemption_id):
    rec = db.query(Redemption).filter_by(id=redemption_id, user_id=uid).with_for_update().first()
    if rec is None:
        raise RewardError("Coupon not found")
    status = rec.current_status()
    if status != "active":
        raise RewardError(f"Coupon is already {status}")
    rec.status, rec.used_at = "used", utcnow()
    db.flush()
    return rec
