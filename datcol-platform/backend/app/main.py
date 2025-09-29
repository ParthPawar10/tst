from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
import logging
import os
import time
import json
from datetime import datetime

from app.core.config import settings
from app.core.database import init_db
from app.api import api_v1_router, api_v2_router

# Set up logging
def setup_logging():
    """Configure comprehensive application logging"""
    # Create logs directory if it doesn't exist
    logs_dir = "logs"
    if not os.path.exists(logs_dir):
        os.makedirs(logs_dir)
    
    # Configure root logging with UTF-8 encoding
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(f'{logs_dir}/app.log', encoding='utf-8'),
            logging.StreamHandler()  # Also log to console
        ]
    )
    
    # Create specialized loggers
    app_logger = logging.getLogger("datcol-platform")
    api_logger = logging.getLogger("datcol-api")
    upload_logger = logging.getLogger("datcol-uploads")
    security_logger = logging.getLogger("datcol-security")
    
    # API request logger with separate file
    api_handler = logging.FileHandler(f'{logs_dir}/api_requests.log', encoding='utf-8')
    api_handler.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))
    api_logger.addHandler(api_handler)
    api_logger.setLevel(logging.INFO)
    
    # Upload logger with separate file
    upload_handler = logging.FileHandler(f'{logs_dir}/uploads.log', encoding='utf-8')
    upload_handler.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))
    upload_logger.addHandler(upload_handler)
    upload_logger.setLevel(logging.INFO)
    
    # Security logger for authentication and authorization events
    security_handler = logging.FileHandler(f'{logs_dir}/security.log', encoding='utf-8')
    security_handler.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))
    security_logger.addHandler(security_handler)
    security_logger.setLevel(logging.INFO)
    
    app_logger.info(f"DataCol Platform starting up at {datetime.now()}")
    return app_logger

def setup_directories():
    """Create necessary directories"""
    directories = [
        "logs",
        "uploads",
        "uploads/images",
        "uploads/audio", 
        "uploads/video",
        "uploads/documents"
    ]
    
    for directory in directories:
        if not os.path.exists(directory):
            os.makedirs(directory)
            print(f"📁 Created directory: {directory}")

# Initialize logging and directories
setup_directories()
logger = setup_logging()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Starting DataCol Platform Backend...")
    logger.info("Initializing database connection...")
    await init_db()
    logger.info("Database initialized successfully")
    logger.info("DataCol Platform ready for requests!")
    yield
    # Shutdown
    logger.info("Shutting down DataCol Platform Backend...")
    logger.info("Shutdown completed")


app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    openapi_url=f"/api/v1/openapi.json" if settings.DEBUG else None,
    lifespan=lifespan
)

# Request logging middleware
@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()
    api_logger = logging.getLogger("datcol-api")
    
    # Log request details
    client_ip = request.client.host if request.client else "unknown"
    user_agent = request.headers.get("user-agent", "unknown")
    
    # Log incoming request
    api_logger.info(f"REQUEST: {request.method} {request.url} - IP: {client_ip} - User-Agent: {user_agent}")
    
    # Process request
    response = await call_next(request)
    
    # Calculate processing time
    process_time = time.time() - start_time
    
    # Log response details
    api_logger.info(f"RESPONSE: {request.method} {request.url} - Status: {response.status_code} - Time: {process_time:.4f}s")
    
    # Log errors separately
    if response.status_code >= 400:
        api_logger.error(f"ERROR: {request.method} {request.url} - Status: {response.status_code} - Time: {process_time:.4f}s")
    
    return response

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Static files
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

# API routes
app.include_router(api_v1_router, prefix="/api/v1")
app.include_router(api_v2_router, prefix="/api/v2")


@app.get("/")
async def root():
    return {
        "message": f"Welcome to {settings.PROJECT_NAME}",
        "versions": {
            "v1": {
                "version": "1.0.0",
                "description": "Traditional Data Collection API",
                "endpoints": "/api/v1/",
                "docs": "/docs" if settings.DEBUG else None
            },
            "v2": {
                "version": "2.0.0", 
                "description": "Premium LLM Training API",
                "endpoints": "/api/v2/",
                "docs": "/docs" if settings.DEBUG else None
            }
        }
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy"}
