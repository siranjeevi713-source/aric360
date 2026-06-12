"""
ARIC 360 – FastAPI Backend Entry Point
"""
import sys
import os

# Ensure backend directory is in path for absolute imports
sys.path.insert(0, os.path.dirname(__file__))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from database import engine, Base
from routers import auth, dashboard, circulars, maps, tasks, evidence, reports, admin
from fastapi.staticfiles import StaticFiles

# ── Create all DB tables ──────────────────────────────────────────────────────
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="ARIC 360 – Compliance Intelligence Platform",
    description="AI-powered regulatory compliance monitoring and MAP management for Indian financial institutions",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# ── CORS ─────────────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routers ───────────────────────────────────────────────────────────────────
app.include_router(auth.router,      prefix="/api/auth",      tags=["Authentication"])
app.include_router(dashboard.router, prefix="/api/dashboard", tags=["Dashboard"])
app.include_router(circulars.router, prefix="/api/circulars", tags=["Circulars"])
app.include_router(maps.router,      prefix="/api/maps",      tags=["MAPs"])
app.include_router(tasks.router,     prefix="/api/tasks",     tags=["Tasks"])
app.include_router(evidence.router,  prefix="/api/evidence",  tags=["Evidence"])
app.include_router(reports.router,   prefix="/api/reports",   tags=["Reports"])
app.include_router(admin.router,     prefix="/api/admin",     tags=["Admin"])

@app.get("/api/health")
def health_check():
    return {
        "status": "healthy",
        "platform": "ARIC 360",
        "version": "1.0.0",
        "docs": "/docs"
    }

# Serve the frontend static files at the root
frontend_dir = os.path.join(os.path.dirname(__file__), "..", "frontend")
if os.path.isdir(frontend_dir):
    app.mount("/", StaticFiles(directory=frontend_dir, html=True), name="frontend")
else:
    @app.get("/")
    def root():
        return {"message": "Frontend not found, API running."}
