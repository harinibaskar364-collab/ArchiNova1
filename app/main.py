import os
import logging
from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.exc import SQLAlchemyError

from backend.app.database import engine, Base
import backend.app.models.models
from backend.app.routes import (
    products_router,
    recommendations_router,
    projects_router,
    estimators_router,
    building_care_router,
    orders_router,
    notifications_router
)

# Configure logger
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("anxshop")

# Create all database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="ANXSHOP API",
    description="AI-Assisted Construction Material Marketplace & Decision-Support Platform - Where Materials Meet Intelligence.",
    version="1.0.0"
)

# Production-configurable CORS
allowed_origins_raw = os.getenv("ALLOWED_ORIGINS", "*")
allowed_origins = [o.strip() for o in allowed_origins_raw.split(",") if o.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins if allowed_origins != ["*"] else ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Auto-seed empty database on startup
@app.on_event("startup")
def startup_db_check():
    try:
        from backend.app.database import SessionLocal
        from backend.app.models.models import Product
        from backend.seed import seed_database
        db = SessionLocal()
        count = db.query(Product).count()
        db.close()
        if count == 0:
            logger.info("Database contains no products. Seeding default catalog and demo data...")
            seed_database()
            logger.info("Automated database seeding complete.")
    except Exception as exc:
        logger.warning(f"Startup check warning: {exc}")

# Friendly Global Error Handlers
@app.exception_handler(SQLAlchemyError)
async def sqlalchemy_exception_handler(request: Request, exc: SQLAlchemyError):
    logger.error(f"Database error on {request.url}: {str(exc)}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": "Database Service Error",
            "message": "A temporary database operational issue occurred. Your data remains secure. Please retry shortly.",
            "friendly_suggestion": "Check connection or re-submit your project workspace."
        }
    )

@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled error on {request.url}: {str(exc)}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": "ANXSHOP Service Encountered an Issue",
            "message": "We could not complete your request at this moment. Our decision-support platform is recalibrating.",
            "friendly_suggestion": "Please review input values and try again."
        }
    )

# Include All Routers under /api
app.include_router(products_router, prefix="/api")
app.include_router(recommendations_router, prefix="/api")
app.include_router(projects_router, prefix="/api")
app.include_router(estimators_router, prefix="/api")
app.include_router(building_care_router, prefix="/api")
app.include_router(orders_router, prefix="/api")
app.include_router(notifications_router, prefix="/api")

@app.get("/api/health")
def health_check():
    return {
        "status": "healthy",
        "database": "connected",
        "platform": "ANXSHOP AI Marketplace"
    }

# Frontend static files serving for unified production deployment
BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT_DIR = os.path.dirname(BACKEND_DIR)
DIST_DIR = os.path.join(ROOT_DIR, "frontend", "dist")

if os.path.exists(DIST_DIR):
    assets_dir = os.path.join(DIST_DIR, "assets")
    if os.path.exists(assets_dir):
        app.mount("/assets", StaticFiles(directory=assets_dir), name="assets")

    @app.get("/{full_path:path}")
    async def serve_spa(full_path: str):
        if full_path.startswith("api") or full_path.startswith("docs") or full_path.startswith("openapi.json"):
            return JSONResponse(status_code=404, content={"detail": "Not Found"})
        requested_file = os.path.join(DIST_DIR, full_path)
        if full_path and os.path.isfile(requested_file):
            return FileResponse(requested_file)
        index_file = os.path.join(DIST_DIR, "index.html")
        if os.path.exists(index_file):
            return FileResponse(index_file)
        return JSONResponse(status_code=404, content={"detail": "Frontend index.html not found"})
else:
    @app.get("/")
    def root():
        return {
            "platform": "ANXSHOP",
            "tagline": "Where Materials Meet Intelligence",
            "status": "Operational",
            "docs_url": "/docs"
        }
