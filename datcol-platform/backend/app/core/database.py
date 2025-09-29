from motor.motor_asyncio import AsyncIOMotorClient
from beanie import init_beanie
from app.core.config import settings

# Import all models here
from app.schemas.user import User, UserStats, Session
from app.schemas.project import Project, DataSample, ProjectStats
from app.schemas.task import Task, TaskAssignment, TaskBatch, WorkSession
from app.schemas.annotation import Annotation, Validation, ConsensusAnnotation, AnnotationHistory
from app.schemas.media import MediaFile, FileVersion, FileDownload, MediaProcessingJob
from app.schemas.system import Organization, Notification, Configuration, ActivityLog, APIUsage, SystemMetrics

# Global database client
mongodb_client: AsyncIOMotorClient = None


async def init_db():
    """Initialize database connection and models"""
    global mongodb_client
    
    # Create MongoDB client
    mongodb_client = AsyncIOMotorClient(settings.MONGODB_URL)
    
    # Initialize Beanie with document models
    await init_beanie(
        database=mongodb_client[settings.DATABASE_NAME],
        document_models=[
            # User models
            User,
            UserStats,
            Session,
            # Project models
            Project,
            DataSample,
            ProjectStats,
            # Task models
            Task,
            TaskAssignment,
            TaskBatch,
            WorkSession,
            # Annotation models
            Annotation,
            Validation,
            ConsensusAnnotation,
            AnnotationHistory,
            # Media models
            MediaFile,
            FileVersion,
            FileDownload,
            MediaProcessingJob,
            # System models
            Organization,
            Notification,
            Configuration,
            ActivityLog,
            APIUsage,
            SystemMetrics
        ]
    )


async def close_db():
    """Close database connection"""
    if mongodb_client:
        mongodb_client.close()


def get_database():
    """Get database instance"""
    return mongodb_client[settings.DATABASE_NAME]
