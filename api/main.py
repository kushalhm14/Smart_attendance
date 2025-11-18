"""
FastAPI Application Entry Point
REST API for Smart Attendance System
"""
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
import logging
from pathlib import Path

from utils import setup_logger

# Setup logger first
logger = setup_logger(__name__)

from api.routes import auth, sessions, reports, audit
# Choose database backend: SQLite or MongoDB
USE_MONGODB = True  # Set to True to use MongoDB, False for SQLite

if USE_MONGODB:
    from api.routes import students_mongo as students, attendance_mongo as attendance
    logger.info("🍃 Using MongoDB backend")
else:
    from api.routes import students, attendance
    logger.info("💾 Using SQLite backend")
    
from database.connection import init_db

# Initialize FastAPI app
app = FastAPI(
    title="Smart Attendance System API",
    description="REST API for face recognition based attendance management",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
)

# CORS middleware for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",  # Vite dev server
        "http://localhost:3000",  # Alternative React port
        "http://localhost:4173",  # Vite preview
        "http://localhost:8080",  # Alternative Vite port
        "http://localhost:8081",  # Alternative Vite port
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files for photos
photos_dir = Path("photos")
if not photos_dir.exists():
    photos_dir.mkdir(parents=True)
    
app.mount("/photos", StaticFiles(directory="photos"), name="photos")

# Include API routers
app.include_router(auth.router, prefix="/api/auth", tags=["Authentication"])
app.include_router(students.router, prefix="/api/students", tags=["Students"])
app.include_router(sessions.router, prefix="/api/sessions", tags=["Sessions"])
app.include_router(attendance.router, prefix="/api/attendance", tags=["Attendance"])
app.include_router(reports.router, prefix="/api/reports", tags=["Reports"])
app.include_router(audit.router, prefix="/api/audit-logs", tags=["Audit Logs"])

# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error. Please try again later."}
    )

# Startup event
@app.on_event("startup")
async def startup_event():
    """Initialize database and services"""
    logger.info("Starting Smart Attendance System API...")
    try:
        init_db()
        logger.info("✅ Database initialized successfully")
    except Exception as e:
        logger.error(f"❌ Failed to initialize database: {e}")
        raise

# Health check endpoint
@app.get("/health")
async def health_check():
    """API health check"""
    return {
        "status": "healthy",
        "version": "1.0.0",
        "service": "Smart Attendance System API"
    }

# Root endpoint
@app.get("/")
async def root():
    """API root"""
    return {
        "message": "Smart Attendance System API",
        "docs": "/api/docs",
        "version": "1.0.0"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "api.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
