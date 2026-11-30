from datetime import datetime, timezone
from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, String, UniqueConstraint
import carbon_calculator as cc
from db import Base


def utcnow():
    return datetime.now(timezone.utc)


def aware(dt):
    return dt if dt is None or dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def iso(dt):
    return aware(dt).isoformat(timespec="seconds") if dt else None


class PasswordResetToken(Base):
    __tablename__ = "password_reset_tokens"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    token_hash = Column(String(64), unique=True, index=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    expires_at = Column(DateTime(timezone=True), nullable=False)
    used_at = Column(DateTime(timezone=True))


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    name = Column(String(80), nullable=False)
    password_hash = Column(String(255), nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    def to_dict(self):
        return {"id": self.id, "name": self.name, "email": self.email, "created_at": iso(self.created_at)}


class Scan(Base):
    __tablename__ = "scans"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    category = Column(String(30), nullable=False)
    material = Column(String(30), nullable=False)
    weight_kg = Column(Float, nullable=False)
    material_source = Column(String(10), nullable=False)
    color = Column(String(40), default="")
    description = Column(String(160), default="")
    footprint_kg_co2e = Column(Float, nullable=False)
    footprint_low = Column(Float)
    footprint_high = Column(Float)
    savings_kg_co2e = Column(Float, nullable=False)
    emission_factor = Column(Float, nullable=False)
    basis = Column(String(10), nullable=False)
    source_ids = Column(String(40), default="")

    def to_dict(self):
        return {
            "id": self.id, "ts": iso(self.created_at), "category": self.category, "material": self.material,
            "weight_kg": self.weight_kg, "material_source": self.material_source, "color": self.color or "",
            "description": self.description or "", "footprint_kg_co2e": self.footprint_kg_co2e,
            "footprint_low": self.footprint_low, "footprint_high": self.footprint_high,
            "savings_kg_co2e": self.savings_kg_co2e, "emission_factor": self.emission_factor,
            "basis": self.basis, "boundary": cc.BOUNDARIES[self.basis], "understates": self.basis == "fibre",
            "sources": cc.resolve_sources([s for s in (self.source_ids or "").split(",") if s]),
        }


class LedgerEntry(Base):
    __tablename__ = "ledger"
    __table_args__ = (UniqueConstraint("user_id", "activity_id", name="uq_user_activity"),)
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    activity_id = Column(String(100), nullable=False)
    points = Column(Integer, nullable=False)
    reason = Column(String(200), nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    def to_dict(self):
        return {"activity_id": self.activity_id, "points": self.points, "reason": self.reason, "ts": iso(self.created_at)}


class Redemption(Base):
    __tablename__ = "redemptions"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    offer_id = Column(String(64), nullable=False)
    title = Column(String(120), nullable=False)
    cost = Column(Integer, nullable=False)
    code = Column(String(20), unique=True, nullable=False)
    status = Column(String(10), default="active", nullable=False)  # active | used
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    expires_at = Column(DateTime(timezone=True), nullable=False)
    used_at = Column(DateTime(timezone=True))

    def current_status(self):
        if self.status == "used":
            return "used"
        return "expired" if aware(self.expires_at) < utcnow() else "active"

    def to_dict(self):
        return {"id": self.id, "offer_id": self.offer_id, "title": self.title, "cost": self.cost, "code": self.code,
                "status": self.current_status(), "ts": iso(self.created_at), "expires_at": iso(self.expires_at),
                "used_at": iso(self.used_at)}


class UserBadge(Base):
    __tablename__ = "user_badges"
    __table_args__ = (UniqueConstraint("user_id", "badge_id", name="uq_user_badge"),)
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    badge_id = Column(String(40), nullable=False)
    awarded_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
