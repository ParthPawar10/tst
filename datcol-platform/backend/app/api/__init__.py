from fastapi import APIRouter
from .auth import router as auth_router
from .users import router as users_router
from .projects import router as projects_router
from .tasks import router as tasks_router
from .annotations import router as annotations_router
from .llm_annotations import router as llm_annotations_router
from .media import router as media_router
from .admin import router as admin_router

# Create API v1 router (Traditional Features)
api_v1_router = APIRouter()

# Include v1 sub-routers
api_v1_router.include_router(auth_router, prefix="/auth", tags=["Authentication"])
api_v1_router.include_router(users_router, prefix="/users", tags=["Users"])
api_v1_router.include_router(projects_router, prefix="/projects", tags=["Projects"])
api_v1_router.include_router(tasks_router, prefix="/tasks", tags=["Tasks"])
api_v1_router.include_router(annotations_router, prefix="/annotations", tags=["Traditional Annotations"])
api_v1_router.include_router(media_router, prefix="/media", tags=["Media"])
api_v1_router.include_router(admin_router, prefix="/admin", tags=["Admin"])

# Create API v2 router (Premium LLM Features)
api_v2_router = APIRouter()

# Include v2 sub-routers (LLM features only - auth handled by v1)
api_v2_router.include_router(llm_annotations_router, prefix="/annotations", tags=["LLM Annotations"])

# Health check endpoints for both versions
@api_v1_router.get("/health")
async def health_check_v1():
    """Health check endpoint for API v1"""
    return {"status": "healthy", "service": "datcol-platform-api", "version": "1.0"}

@api_v2_router.get("/health")
async def health_check_v2():
    """Health check endpoint for API v2"""
    return {"status": "healthy", "service": "datcol-platform-api", "version": "2.0"}

@api_v1_router.get("/")
async def root_v1():
    """Root endpoint with API v1 information"""
    return {
        "name": "DataCol Platform API v1",
        "version": "1.0.0",
        "description": "Traditional Data Collection and Annotation Platform API",
        "features": ["Text", "Audio", "Image", "Video", "Traditional Annotations"],
        "documentation": "/docs"
    }

@api_v2_router.get("/")
async def root_v2():
    """Root endpoint with API v2 information"""
    return {
        "name": "DataCol Platform API v2",
        "version": "2.0.0",
        "description": "Premium LLM Training and AI Model Annotation Platform API",
        "features": ["LLM Annotations", "AI Model Training", "Premium Features"],
        "documentation": "/docs"
    }
