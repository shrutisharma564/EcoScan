cd backend
if (!(Test-Path venv)) { py -m venv venv }
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
if (!(Test-Path .env)) { Copy-Item .env.example .env; Write-Host "Edit backend\.env and add GEMINI_API_KEY" }
uvicorn main:app --reload
