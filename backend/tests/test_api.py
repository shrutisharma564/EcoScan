import io, os, sys, tempfile
_tmp = tempfile.mkdtemp()
os.environ["DATABASE_URL"] = os.environ.get("TEST_DATABASE_URL", f"sqlite:///{_tmp}/test.db")
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from datetime import timedelta
import pytest
from fastapi.testclient import TestClient
from PIL import Image
import main, ai_service, carbon_calculator as cc, security
from db import Base, SessionLocal, engine
from models import Redemption, utcnow

client = TestClient(main.app)
FAKE = {"category": "t-shirt", "subcategory": "casual", "color": "white", "material": "cotton",
        "material_confidence": "medium", "pattern": "plain", "description": "White tee"}


@pytest.fixture(autouse=True)
def clean():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    security._hits.clear()


def signup(email="a@example.com", name="Asha", pw="password123"):
    r = client.post("/api/auth/signup", json={"name": name, "email": email, "password": pw})
    assert r.status_code == 201, r.text
    return {"Authorization": "Bearer " + r.json()["token"]}


def calc(h, **kw):
    body = {"category": "t-shirt", "material": "cotton", "weight_kg": 0.2, "material_source": "user"}
    body.update(kw)
    return client.post("/api/calculate", json=body, headers=h)


def png():
    b = io.BytesIO(); Image.new("RGB", (50, 50), "white").save(b, "PNG"); return b.getvalue()


def test_health():
    assert client.get("/health").json() == {"status": "healthy"}


def test_auth_flow():
    assert client.post("/api/auth/signup", json={"name": "x", "email": "bad", "password": "password123"}).status_code == 422
    assert client.post("/api/auth/signup", json={"name": "x", "email": "a@b.co", "password": "short"}).status_code == 422
    h = signup()
    assert client.post("/api/auth/signup", json={"name": "y", "email": "A@Example.com", "password": "password123"}).status_code == 409
    assert client.get("/api/auth/me", headers=h).json()["user"]["email"] == "a@example.com"
    assert client.post("/api/auth/login", json={"email": "a@example.com", "password": "wrongpass"}).status_code == 401
    assert client.post("/api/auth/login", json={"email": "a@example.com", "password": "password123"}).status_code == 200
    assert client.patch("/api/auth/me", json={"name": "New"}, headers=h).json()["user"]["name"] == "New"


def test_protected_endpoints():
    for path in ("/api/history", "/api/dashboard", "/api/rewards", "/api/badges"):
        assert client.get(path).status_code == 401
    assert client.get("/api/history", headers={"Authorization": "Bearer garbage"}).status_code == 401
    assert client.post("/api/calculate", json={}).status_code == 401


def test_password_not_stored_plain():
    signup()
    from models import User
    with SessionLocal() as db:
        u = db.query(User).one()
        assert u.password_hash != "password123" and u.password_hash.startswith("$2")


def test_image_validation():
    h = signup()
    f = lambda n, d: {"file": (n, d, "image/png")}
    assert client.post("/api/analyze", files=f("a.pdf", b"%PDF"), headers=h).status_code == 400
    assert client.post("/api/analyze", files=f("a.png", b""), headers=h).status_code == 400
    assert client.post("/api/analyze", files=f("a.png", b"notimage"), headers=h).status_code == 400
    assert client.post("/api/analyze", files=f("a.png", b"0" * (5 * 1024 * 1024 + 10)), headers=h).status_code == 400


def test_ai_validation_and_analyze(monkeypatch):
    assert ai_service.validate_result({**FAKE, "is_clothing": True})["material"] == "cotton"
    assert ai_service.validate_result({**FAKE, "is_clothing": True, "material": "gold"})["material"] == "unknown"
    with pytest.raises(ai_service.NotClothingError):
        ai_service.validate_result({"is_clothing": False})
    with pytest.raises(ai_service.AIError):
        ai_service._parse("not json")
    h = signup()
    monkeypatch.setattr(ai_service, "analyze_image", lambda b, m: FAKE)
    r = client.post("/api/analyze", files={"file": ("a.png", png(), "image/png")}, headers=h)
    assert r.status_code == 200 and r.json()["estimate"]["footprint_kg_co2e"] > 0 and r.json()["estimate"]["sources"]

    def boom(b, m): raise ai_service.AIError("down")
    monkeypatch.setattr(ai_service, "analyze_image", boom)
    assert client.post("/api/analyze", files={"file": ("a.png", png(), "image/png")}, headers=h).status_code == 502


def test_carbon_values_and_sources():
    assert cc.calculate_carbon(0.2, 10) == 2.0
    assert cc.calculate_savings(2, 5) == 0
    for w in (0, -1, 99):
        with pytest.raises(cc.CarbonError):
            cc.calculate_carbon(w, 10)
    e = cc.estimate("t-shirt", "cotton", 0.2)
    assert e["footprint_kg_co2e"] == 2.82 and e["footprint_high"] == 6.4 and e["basis"] == "garment"
    assert cc.estimate("t-shirt", "wool", 1)["understates"] is True
    for name, entry in cc._DATA["materials"].items():
        assert (entry["factor"] is None) == (name == "unknown")
        assert entry["factor"] is None or entry["source_ids"]  # every factor has a cited source
    h = signup()
    assert calc(h, material="unknown").status_code == 422
    assert calc(h, weight_kg=-1).status_code == 422
    assert calc(h, category="spaceship").status_code == 422
    assert calc(h).json()["scan"]["footprint_kg_co2e"] == calc(h).json()["scan"]["footprint_kg_co2e"]


def test_points_badges_and_persistence():
    h = signup()
    r = calc(h).json()
    assert r["points_earned"] == 40 and r["recommendations"] and any(b["id"] == "first_scan" for b in r["new_badges"])
    assert calc(h).json()["points_earned"] == 20
    assert calc(h).json()["points_earned"] == 45
    assert calc(h).json()["points_earned"] == 20
    assert len(client.get("/api/history", headers=h).json()["scans"]) == 4
    d = client.get("/api/dashboard", headers=h).json()
    assert d["total_scans"] == 4 and d["monthly"][-1]["scans"] == 4 and d["material_footprint"]["cotton"] > 0
    assert len(d["monthly"]) == 6 and d["badges_earned"] >= 1


def test_users_are_isolated():
    h1, h2 = signup("a@example.com"), signup("b@example.com", "Bo")
    calc(h1); calc(h1)
    assert client.get("/api/dashboard", headers=h2).json()["total_scans"] == 0
    assert client.get("/api/rewards", headers=h2).json()["balance"] == 0
    assert calc(h2).json()["points_earned"] == 40  # own first-scan bonus
    assert client.post("/api/rewards/redeem", json={"offer_id": "offer_discount"}, headers=h2).status_code == 400


def test_redemption_status_and_expiry():
    h = signup()
    assert client.post("/api/rewards/redeem", json={"offer_id": "offer_discount"}, headers=h).status_code == 400
    for _ in range(2): calc(h)
    bal = client.get("/api/rewards", headers=h).json()["balance"]
    r = client.post("/api/rewards/redeem", json={"offer_id": "offer_discount"}, headers=h)
    assert r.status_code == 200 and r.json()["balance"] == bal - 50 and r.json()["redemption"]["status"] == "active"
    rid = r.json()["redemption"]["id"]
    assert client.post("/api/rewards/redeem", json={"offer_id": "nope"}, headers=h).status_code == 400
    assert client.post(f"/api/rewards/redemptions/{rid}/use", headers=h).json()["redemption"]["status"] == "used"
    assert client.post(f"/api/rewards/redemptions/{rid}/use", headers=h).status_code == 400
    calc(h); calc(h)
    r2 = client.post("/api/rewards/redeem", json={"offer_id": "offer_discount"}, headers=h).json()["redemption"]
    with SessionLocal() as db:
        rec = db.get(Redemption, r2["id"]); rec.expires_at = utcnow() - timedelta(days=1); db.commit()
    reds = client.get("/api/rewards", headers=h).json()["redemptions"]
    assert {x["id"]: x["status"] for x in reds}[r2["id"]] == "expired"
    assert client.post(f"/api/rewards/redemptions/{r2['id']}/use", headers=h).status_code == 400
    h2 = signup("c@example.com")
    assert client.post(f"/api/rewards/redemptions/{rid}/use", headers=h2).status_code == 400  # not someone else's coupon


def test_password_reset_flow(monkeypatch):
    import auth
    from models import PasswordResetToken, User

    sent = {}
    monkeypatch.setattr(auth, "_send_reset_email", lambda email, token: sent.update(email=email, token=token))
    signup("reset@example.com")
    response = client.post("/api/auth/forgot-password", json={"email": "RESET@example.com"})
    assert response.status_code == 200
    assert sent["email"] == "reset@example.com"
    assert response.json()["message"].startswith("If an account exists")
    changed = client.post("/api/auth/reset-password", json={"token": sent["token"], "password": "newpassword123"})
    assert changed.status_code == 200
    assert client.post("/api/auth/login", json={"email": "reset@example.com", "password": "password123"}).status_code == 401
    assert client.post("/api/auth/login", json={"email": "reset@example.com", "password": "newpassword123"}).status_code == 200
    assert client.post("/api/auth/reset-password", json={"token": sent["token"], "password": "anotherpass123"}).status_code == 400


def test_forgot_password_does_not_reveal_unknown_email(monkeypatch):
    import auth
    monkeypatch.setattr(auth, "_send_reset_email", lambda email, token: None)
    known = client.post("/api/auth/forgot-password", json={"email": "unknown@example.com"})
    signup("known@example.com")
    existing = client.post("/api/auth/forgot-password", json={"email": "known@example.com"})
    assert known.status_code == existing.status_code == 200
    assert known.json() == existing.json()


def test_profile_change_password_link_uses_authenticated_email(monkeypatch):
    import auth
    sent = {}
    monkeypatch.setattr(auth, "_send_reset_email", lambda email, token: sent.update(email=email, token=token))
    headers = signup("profile@example.com")
    response = client.post("/api/auth/change-password-link", headers=headers)
    assert response.status_code == 200
    assert sent["email"] == "profile@example.com"
