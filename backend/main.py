import os
from dotenv import load_dotenv

load_dotenv()
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

import auth, api, models  # noqa: F401  (models import registers tables)
from db import Base, engine

Base.metadata.create_all(engine)  # use Alembic for schema migrations in a long-lived deployment

app = FastAPI(title="EcoScan API", version="2.0.0")
origins = [o.strip() for o in os.getenv("ALLOWED_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173").split(",") if o.strip()]
app.add_middleware(CORSMiddleware, allow_origins=origins, allow_credentials=True,
                   allow_methods=["GET", "POST", "PATCH"], allow_headers=["*"])
app.include_router(auth.router)
app.include_router(api.router)


@app.get("/")
def home():
    return {"message": "EcoScan API is running"}


@app.get("/health")
def health():
    return {"status": "healthy"}
