# Deployment (Render + Vercel)

## 1. Push to GitHub
`git init && git add . && git commit -m "EcoScan" && git branch -M main && git remote add origin <URL> && git push -u origin main`

## 2. Backend + PostgreSQL on Render
1. Render dashboard > New > **Blueprint** > pick your repo (uses `render.yaml`: web service + PostgreSQL).
2. When asked, set `GEMINI_API_KEY`. Leave `ALLOWED_ORIGINS` for now.
3. After deploy, open `https://<your-api>.onrender.com/health` (should return healthy) and `/docs`.
4. Check current Render free-tier limits (free services can sleep, free databases can expire); use a paid plan for a permanent demo.

## 3. Frontend on Vercel
1. New Project > import repo > **Root Directory = `frontend`**.
2. Environment variable: `VITE_API_URL=https://<your-api>.onrender.com`
3. Deploy, copy the Vercel URL.

## 4. Connect them
Render > ecoscan-api > Environment > `ALLOWED_ORIGINS=https://<your-app>.vercel.app` (no trailing slash) > save (redeploys).

## 5. Final live test
Sign up > scan a real photo > calculate > dashboard > redeem > refresh > log out/in (data must remain) > test on phone.
