import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .api.routes import auth, health, maintenance, orders, predict

app = FastAPI(
    title="AeroSecure AI API",
    description="Backend API for the AeroSecure AI prototype",
    version="0.1.0",
)

default_origins = (
    "http://localhost:3000,http://127.0.0.1:3000,"
    "http://localhost:5173,http://127.0.0.1:5173"
)
allowed_origins = [
    origin.strip()
    for origin in os.getenv("AEROSECURE_CORS_ORIGINS", default_origins).split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)

app.include_router(health.router)
app.include_router(auth.router)
app.include_router(predict.router)
app.include_router(orders.router)
app.include_router(maintenance.router)


@app.get("/")
def root():
    return {"message": "AeroSecure AI backend is running"}
