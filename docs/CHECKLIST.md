# EcoScan status

Legend: DONE = built and verified in this build (tests/build). CHECK = built, but needs YOUR verification. PENDING = not done yet.

| # | Item | Status | Notes |
|---|------|--------|-------|
| 1 | Existing project run and test | CHECK | 10 backend tests pass on SQLite and PostgreSQL 16; frontend type-check + build pass; live API smoke test done. Run it on your PC. |
| 2 | Login / Signup | DONE | bcrypt-hashed passwords, JWT, per-user data, login rate limit |
| 3 | PostgreSQL | DONE | SQLAlchemy models; tested on PostgreSQL 16 (SQLite default for local dev) |
| 4 | Carbon factors with sources | CHECK | Cited from 2 papers (`docs/EMISSION_SOURCES.md`); fibre-only values flagged; please re-verify numbers |
| 5 | Dashboard and analytics | DONE | Totals, monthly savings chart, material chart, category breakdown |
| 6 | Rewards and achievements | DONE | Redemption history, coupon status (active/used/expired), expiry, 6 badges. Offers are SAMPLE only |
| 7 | UI / mobile | CHECK | Responsive CSS + hamburger menu; not visually tested on a real phone by me |
| 8 | Testing and security | CHECK | Auth, isolation, validation, rate limits tested. Real Gemini calls untested: use `backend/scripts/test_gemini.py` |
| 9 | Deployment | PENDING | `render.yaml`, `vercel.json`, `docs/DEPLOYMENT.md` ready; nothing is deployed yet |

Extras included: user profile, impact analytics, rule-based eco recommendations (reuse/care/repair/donate/recycle), badges.
Not included: email verification, password reset, real coupon partners.
