import os
import sys
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
import uvicorn

from app.config import BASE_DIR
from app.database import init_db
from app.backup_service import create_backup
from app.routes import products, invoices, settings

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("billing_app")

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Initialize Database
    logger.info("Initializing Shree Vishwakarma Industry Billing Database...")
    init_db()
    logger.info("Database initialized successfully.")
    yield
    # Shutdown: Automatic Graceful Local Backup
    logger.info("Graceful app shutdown triggered. Running automatic local backup...")
    try:
        backup_path = create_backup()
        logger.info(f"Automatic shutdown backup created at: {backup_path}")
    except Exception as e:
        logger.error(f"Automatic shutdown backup failed: {e}")

app = FastAPI(
    title="Shree Vishwakarma Industry Billing",
    description="Single-user desktop billing system",
    version="1.0.0",
    lifespan=lifespan
)

# Mount static files
app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")

# Register routers
app.include_router(invoices.router)
app.include_router(products.router)
app.include_router(settings.router)

if __name__ == "__main__":
    # Local only - bind strictly to 127.0.0.1
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=False)
