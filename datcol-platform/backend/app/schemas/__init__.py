"""
Database schemas initialization for the Data Collection Platform.

This module initializes all the Beanie document models and provides
easy imports for the entire application.
"""

# Import all document models
from .user import User, UserStats, Session
from .project import Project, DataSample, ProjectStats
from .task import Task, TaskAssignment, TaskBatch, WorkSession
from .annotation import Annotation, Validation, ConsensusAnnotation, AnnotationHistory
from .media import MediaFile, FileVersion, FileDownload, MediaProcessingJob
from .system import Organization, Notification, Configuration, ActivityLog, APIUsage, SystemMetrics

# List of all document models for Beanie initialization
__all__ = [
    # User models
    "User",
    "UserStats", 
    "Session",
    
    # Project models
    "Project",
    "DataSample",
    "ProjectStats",
    
    # Task models
    "Task",
    "TaskAssignment",
    "TaskBatch",
    "WorkSession",
    
    # Annotation models
    "Annotation",
    "Validation",
    "ConsensusAnnotation",
    "AnnotationHistory",
    
    # Media models
    "MediaFile",
    "FileVersion",
    "FileDownload", 
    "MediaProcessingJob",
    
    # System models
    "Organization",
    "Notification",
    "Configuration",
    "ActivityLog",
    "APIUsage",
    "SystemMetrics",
]

# Document models list for database initialization
DOCUMENT_MODELS = [
    User,
    UserStats,
    Session,
    Project,
    DataSample,
    ProjectStats,
    Task,
    TaskAssignment,
    TaskBatch,
    WorkSession,
    Annotation,
    Validation,
    ConsensusAnnotation,
    AnnotationHistory,
    MediaFile,
    FileVersion,
    FileDownload,
    MediaProcessingJob,
    Organization,
    Notification,
    Configuration,
    ActivityLog,
    APIUsage,
    SystemMetrics,
]
