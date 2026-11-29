from datetime import datetime, timezone
from typing import Literal, Optional
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
import ai_service, badges, recommendations, rewards
import carbon_calculator as cc
from db import get_db
from models import LedgerEntry, Redemption, Scan, User, aware
from security import current_user, rate_limit

router = APIRouter(prefix="/api")


@router.post("/analyze", dependencies=[Depends(rate_limit(20, 60))])
async def analyze(file: UploadFile = File(...), user: User = Depends(current_user)):
    raw = await file.read(ai_service.MAX_BYTES + 1)
    try:
        img, mime = ai_service.prepare_image(raw, file.filename or "")
        result = ai_service.analyze_image(img, mime)
    except ai_service.ImageError as e:
        raise HTTPException(400, str(e))
    except ai_service.NotClothingError as e:
        raise HTTPException(422, str(e))
    except ai_service.AIError as e:
        raise HTTPException(502, str(e))
    weight = cc.default_weight(result["category"])
    estimate = None
    if cc.get_factor(result["material"])["factor"] is not None:
        estimate = cc.estimate(result["category"], result["material"], weight)
        estimate["sources"] = cc.resolve_sources(estimate.pop("source_ids"))
    return {"recognition": result, "suggested_weight_kg": weight, "estimate": estimate, "needs_confirmation": True}


class CalcRequest(BaseModel):
    category: str
    material: str
    weight_kg: float = Field(gt=0, le=cc.MAX_WEIGHT_KG)
    material_source: Literal["ai", "user"] = "user"
    color: Optional[str] = Field(default="", max_length=40)
    description: Optional[str] = Field(default="", max_length=160)


@router.post("/calculate", dependencies=[Depends(rate_limit(60, 60))])
def calculate(req: CalcRequest, user: User = Depends(current_user), db: Session = Depends(get_db)):
    try:
        est = cc.estimate(req.category, req.material, req.weight_kg)
    except cc.CarbonError as e:
        raise HTTPException(422, str(e))
    scan = Scan(user_id=user.id, category=req.category.lower(), material=req.material.lower(), weight_kg=req.weight_kg,
                material_source=req.material_source, color=req.color or "", description=req.description or "",
                footprint_kg_co2e=est["footprint_kg_co2e"], footprint_low=est["footprint_low"],
                footprint_high=est["footprint_high"], savings_kg_co2e=est["savings_kg_co2e"],
                emission_factor=est["emission_factor"], basis=est["basis"], source_ids=",".join(est["source_ids"]))
    db.add(scan)
    db.flush()
    awarded = rewards.award_for_scan(db, user.id, scan)
    new_badges = badges.evaluate(db, user.id)
    bal = rewards.balance(db, user.id)
    db.commit()
    return {"scan": scan.to_dict(), "points_awarded": [a.to_dict() for a in awarded],
            "points_earned": sum(a.points for a in awarded), "balance": bal, "new_badges": new_badges,
            "recommendations": recommendations.for_garment(scan.category, scan.material)}


@router.get("/history")
def history(user: User = Depends(current_user), db: Session = Depends(get_db)):
    rows = db.query(Scan).filter(Scan.user_id == user.id).order_by(Scan.created_at.desc(), Scan.id.desc()).all()
    return {"scans": [s.to_dict() for s in rows]}


def _monthly(scans, months=6):
    now = datetime.now(timezone.utc)
    keys = []
    for i in range(months - 1, -1, -1):
        y, m = now.year, now.month - i
        while m <= 0:
            m, y = m + 12, y - 1
        keys.append(f"{y}-{m:02d}")
    data = {k: {"month": k, "scans": 0, "footprint_kg_co2e": 0.0, "savings_kg_co2e": 0.0} for k in keys}
    for s in scans:
        row = data.get(aware(s.created_at).strftime("%Y-%m"))
        if row:
            row["scans"] += 1
            row["footprint_kg_co2e"] = round(row["footprint_kg_co2e"] + s.footprint_kg_co2e, 3)
            row["savings_kg_co2e"] = round(row["savings_kg_co2e"] + s.savings_kg_co2e, 3)
    return list(data.values())


@router.get("/dashboard")
def dashboard(user: User = Depends(current_user), db: Session = Depends(get_db)):
    scans = db.query(Scan).filter(Scan.user_id == user.id).order_by(Scan.created_at.desc(), Scan.id.desc()).all()
    cats, mats = {}, {}
    for s in scans:
        cats[s.category] = cats.get(s.category, 0) + 1
        mats[s.material] = round(mats.get(s.material, 0) + s.footprint_kg_co2e, 3)
    cat = badges.catalog(db, user.id)
    return {
        "total_scans": len(scans),
        "total_footprint_kg_co2e": round(sum(s.footprint_kg_co2e for s in scans), 3),
        "total_savings_kg_co2e": round(sum(s.savings_kg_co2e for s in scans), 3),
        "points": rewards.balance(db, user.id),
        "recent_scans": [s.to_dict() for s in scans[:5]],
        "category_breakdown": cats,
        "material_footprint": mats,
        "monthly": _monthly(scans),
        "badges_earned": sum(1 for b in cat if b["earned"]),
        "badges_total": len(cat),
    }


@router.get("/badges")
def get_badges(user: User = Depends(current_user), db: Session = Depends(get_db)):
    return {"badges": badges.catalog(db, user.id)}


@router.get("/rewards")
def get_rewards(user: User = Depends(current_user), db: Session = Depends(get_db)):
    ledger = db.query(LedgerEntry).filter_by(user_id=user.id).order_by(LedgerEntry.id.desc()).limit(30).all()
    reds = db.query(Redemption).filter_by(user_id=user.id).order_by(Redemption.id.desc()).all()
    return {"balance": rewards.balance(db, user.id), "offers": rewards.OFFERS,
            "ledger": [e.to_dict() for e in ledger], "redemptions": [r.to_dict() for r in reds]}


class RedeemRequest(BaseModel):
    offer_id: str = Field(min_length=1, max_length=64)


@router.post("/rewards/redeem", dependencies=[Depends(rate_limit(30, 60))])
def redeem(req: RedeemRequest, user: User = Depends(current_user), db: Session = Depends(get_db)):
    try:
        rec = rewards.redeem(db, user.id, req.offer_id)
        bal = rewards.balance(db, user.id)
        db.commit()
    except rewards.RewardError as e:
        db.rollback()
        raise HTTPException(400, str(e))
    return {"redemption": rec.to_dict(), "balance": bal}


@router.post("/rewards/redemptions/{redemption_id}/use")
def use_coupon(redemption_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    try:
        rec = rewards.mark_used(db, user.id, redemption_id)
        db.commit()
    except rewards.RewardError as e:
        db.rollback()
        raise HTTPException(400, str(e))
    return {"redemption": rec.to_dict()}
