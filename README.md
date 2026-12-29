# EcoScan – AI-Powered Clothing Carbon Footprint Scanner

*Scan your clothes. Understand your impact. Choose a greener future.*

## Live Demo

- **Live Website:** [Open EcoScan](https://eco-scan-zeta.vercel.app/)
- **Demo Video:** [Watch EcoScan Live Demo](https://drive.google.com/file/d/110fM6GLEywEdPteR7KVPvPhJCVgyZzqY/view?usp=drivesdk)
- **Backend API:** [EcoScan API](https://ecoscan-api-4nkc.onrender.com/)
- **API Documentation:** [Explore API Docs](https://ecoscan-api-4nkc.onrender.com/docs)

> **Note:** The backend is hosted on Render's free plan and may take some time to wake up after inactivity.

## Overview

EcoScan is an AI-powered clothing carbon footprint scanner that helps users understand the environmental impact of their clothing.

Upload a clothing image and Google Gemini AI identifies the garment. A Python (FastAPI) engine estimates its carbon footprint and potential reuse savings using research-based emission factors.

Users can track their scans, earn points and badges, explore sustainable recommendations, and manage their activity through a personal dashboard.

Each user has a private account. PostgreSQL is supported for deployment, while SQLite is used for local development.

## Key Features

- **User Authentication:** Secure signup and login with email-based password recovery.
- **AI-Powered Clothing Scanner:** Upload JPG, PNG, or WEBP images (up to 5 MB).
- **Gemini AI Recognition:** Identifies garment category, material, colour, and pattern.
- **Manual Confirmation:** Allows users to review and correct detected details.
- **Carbon Footprint Calculator:** Estimates CO₂e using documented emission factors.
- **Reuse Savings:** Shows potential emissions saved by reusing clothing.
- **Dashboard:** Tracks user activity and environmental impact.
- **Rewards and Badges:** Earn points through scans and eco-friendly activities.
- **Scan History:** Review previous clothing scans.
- **Eco Recommendations:** Explore reuse, care, repair, donation, and recycling options.

## Project Screenshots

### 1. About EcoScan
![About EcoScan](docs/screenshots/about.png)

### 2. Login
![Login](docs/screenshots/login.png)

### 3. Dashboard
![Dashboard](docs/screenshots/dashboard.png)

### 4. Clothing Scanner
![Clothing Scanner](docs/screenshots/scanner.png)

### 5. AI Scan Result
![AI Scan Result](docs/screenshots/scan-result.png)

### 6. Scan History
![Scan History](docs/screenshots/scan-history.png)

### 7. Rewards
![Rewards](docs/screenshots/rewards.png)

## Tech Stack

| Layer | Technologies |
|---|---|
| Frontend | React, TypeScript, Vite, CSS |
| Backend | Python, FastAPI |
| AI | Google Gemini API (`google-genai`) |
| Database | SQLAlchemy, PostgreSQL, SQLite |
| Communication | REST API, JSON, JWT |
| Deployment | Vercel, Render |

## Run Locally (Windows PowerShell)

### Prerequisites

- Python 3.12+
- Node.js and npm
- Gemini API key from Google AI Studio

### 1. Clone the Repository

```bash
git clone https://github.com/shrutisharma564/EcoScan.git
cd EcoScan
```

### 2. Configure the Backend

Create your environment file:

```powershell
Copy-Item backend\.env.example backend\.env
```

Edit `backend\.env` and configure:

```env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-3.5-flash-lite
SECRET_KEY=your_long_random_secret
DATABASE_URL=sqlite:///./ecoscan.db
ALLOWED_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
ENV=development
RESEND_API_KEY=your_resend_api_key
EMAIL_FROM=EcoScan <your-verified-sender-domain>
FRONTEND_URL=http://localhost:5173
```

Use your own API key and a strong random secret. Never commit `.env` to GitHub.

### 3. Start the Backend

```powershell
.\run_backend.ps1
```

Backend API documentation:

```text
http://127.0.0.1:8000/docs
```

### 4. Start the Frontend

Open a new terminal:

```powershell
.\run_frontend.ps1
```

Open the application:

```text
http://localhost:5173
```

### 5. Optional Testing

```powershell
cd backend
python scripts/test_gemini.py shirt.jpg jeans.png
pytest
```

For PostgreSQL, configure `DATABASE_URL` in `backend/.env` with your database connection string.

## Environment Variables

| Variable | Purpose |
|---|---|
| `GEMINI_API_KEY` | Gemini API authentication |
| `GEMINI_MODEL` | Gemini model selection |
| `SECRET_KEY` | JWT signing secret |
| `DATABASE_URL` | Database connection |
| `ALLOWED_ORIGINS` | Backend CORS allow-list |
| `ENV` | Application environment |
| `RESEND_API_KEY` | Resend email API key for password reset |
| `EMAIL_FROM` | Verified sender address configured in Resend |
| `FRONTEND_URL` | Frontend URL used to build reset links |
| `VITE_API_URL` | Frontend backend API URL |

## Architecture

```text
React + TypeScript
       |
       | REST / JSON + JWT
       v
    FastAPI
       |
       +---- Gemini AI Service
       |
       +---- Carbon Footprint Engine
       |
       +---- Reward / Badge Engine
       |
       +---- SQLAlchemy
                 |
            PostgreSQL
            / SQLite
```

## Carbon Footprint Methodology

The estimated footprint is calculated using:

**Footprint = Garment Weight (kg) × Emission Factor (kg CO₂e/kg)**

Potential reuse savings are estimated by comparing new garment production emissions against reuse, assuming zero new production emissions for the reused garment within the same system boundary.

Emission factors are based on the research papers documented in [`docs/EMISSION_SOURCES.md`](docs/EMISSION_SOURCES.md).

The estimates represent cradle-to-gate garment production and are not certified measurements. Fibre-only factors are flagged as potentially understating the total footprint.

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/auth/signup` | User registration |
| POST | `/api/auth/login` | User login |
| POST | `/api/auth/forgot-password` | Send reset link to registered email |
| POST | `/api/auth/change-password-link` | Send reset link for logged-in user |
| POST | `/api/auth/reset-password` | Set a new password using reset token |
| GET / PATCH | `/api/auth/me` | User profile |
| POST | `/api/analyze` | AI clothing analysis |
| POST | `/api/calculate` | Carbon calculation |
| GET | `/api/history` | Scan history |
| GET | `/api/dashboard` | Dashboard data |
| GET | `/api/badges` | User badges |
| GET | `/api/rewards` | Available rewards |
| POST | `/api/rewards/redeem` | Redeem rewards |
| POST | `/api/rewards/redemptions/{id}/use` | Use redemption |
| GET | `/health` | Health check |

Protected endpoints require a Bearer token.

## Rewards System

Users earn points through activities:

- First successful scan: 20 points
- Complete clothing details: 10 points
- User-verified material: 10 points
- Three-scan challenge: 25 points (once)

The application includes sample reward offers costing 50, 80, and 120 points, with sample validity periods of 30, 45, and 60 days.

**Note:** Current reward offers are for demonstration purposes. Real coupon redemption requires partner integration.

## Security

- Password hashing using bcrypt
- Single-use, 30-minute password reset tokens stored as SHA-256 hashes
- Generic forgot-password response to reduce account enumeration
- JWT-based authentication (7-day validity)
- Per-user data isolation
- Image type, size, and content validation
- Image resizing before AI processing
- Backend-only Gemini API key
- CORS allow-list and rate limiting

Authentication tokens are currently stored in localStorage. HttpOnly cookie-based authentication is a possible future improvement.

## Deployment and Documentation

EcoScan is deployed using:

- **Frontend:** Vercel
- **Backend:** Render
- **Database:** PostgreSQL

Additional documentation:

- [`docs/DEPLOYMENT.md`](docs/DEPLOYMENT.md) – Deployment instructions
- [`docs/CHECKLIST.md`](docs/CHECKLIST.md) – Project completion checklist
- [`docs/EMISSION_SOURCES.md`](docs/EMISSION_SOURCES.md) – Research references

## Future Scope

- Email verification
- Alembic database migrations
- Real coupon and sustainability partner integrations
- Use-phase and end-of-life lifecycle emissions
- Additional research-backed emission factors

---

**EcoScan – Making sustainable clothing choices easier, one scan at a time.**
