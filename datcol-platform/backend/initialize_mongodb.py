#!/usr/bin/env python3
"""
Initialize MongoDB with proper collections, indexes, and sample data
This script ensures MongoDB is properly configured for the DataCol platform
"""

import asyncio
import logging
from datetime import datetime
from motor.motor_asyncio import AsyncIOMotorClient
from beanie import init_beanie
import sys
import os

# Add parent directory to path so we can import our schemas
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.schemas.user import User
from app.schemas.project import Project, AnnotationRequirement, QualityControl, ProjectStats, DataSample
from app.schemas.task import Task, TaskBatch
from app.schemas.media import MediaFile
from app.schemas.system import SystemMetrics, ActivityLog, Notification, Configuration

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def initialize_database():
    """Initialize MongoDB with proper schemas and sample data"""
    
    # Connect to MongoDB
    client = AsyncIOMotorClient("mongodb://localhost:27017")
    database = client["datcol_platform"]
    
    # Initialize Beanie with all document models
    await init_beanie(
        database=database,
        document_models=[
            User, Project, ProjectStats, DataSample,
            Task, TaskBatch, MediaFile,
            SystemMetrics, ActivityLog, Notification, Configuration
        ]
    )
    
    logger.info("✅ Connected to MongoDB and initialized Beanie")
    
    # Create indexes for better performance
    await create_indexes()
    
    # Check if we already have data
    user_count = await User.count()
    project_count = await Project.count()
    
    if user_count == 0:
        await create_default_users()
        logger.info("✅ Created default users")
    else:
        logger.info(f"ℹ️ Found {user_count} existing users")
    
    if project_count == 0:
        await create_sample_projects()
        logger.info("✅ Created sample projects")
    else:
        logger.info(f"ℹ️ Found {project_count} existing projects")
    
    # Create system configuration
    config = await Configuration.find_one(Configuration.key == "system_settings")
    if not config:
        config = Configuration(
            config_id="system_settings",
            type="system",
            key="system_settings",
            value={
                "maintenance_mode": False,
                "max_upload_size": 100 * 1024 * 1024,  # 100MB
                "allowed_file_types": [".txt", ".pdf", ".jpg", ".png", ".mp4", ".mp3", ".wav"],
                "default_project_settings": {
                    "validation_required": True,
                    "min_agreement_score": 0.8
                }
            },
            data_type="json"
        )
        await config.insert()
        logger.info("✅ Created system configuration")
    
    logger.info("🎉 MongoDB initialization complete!")

async def create_indexes():
    """Create database indexes for better performance"""
    try:
        # User indexes
        await User.get_motor_collection().create_index("username")
        await User.get_motor_collection().create_index("email")
        await User.get_motor_collection().create_index("role")
        
        # Project indexes
        await Project.get_motor_collection().create_index("owner_id")
        await Project.get_motor_collection().create_index("status")
        await Project.get_motor_collection().create_index("data_type")
        
        # Task indexes
        await Task.get_motor_collection().create_index("project_id")
        await Task.get_motor_collection().create_index("status")
        await Task.get_motor_collection().create_index("assigned_to")
        await Task.get_motor_collection().create_index("created_by")
        
        # TaskBatch indexes
        await TaskBatch.get_motor_collection().create_index("project_id")
        await TaskBatch.get_motor_collection().create_index("status")
        
        logger.info("✅ Created database indexes")
    except Exception as e:
        logger.warning(f"⚠️ Index creation warning: {e} (indexes may already exist)")

async def create_default_users():
    """Create default admin and test users"""
    from passlib.context import CryptContext
    
    pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
    
    from app.schemas.user import UserSkills
    
    # Admin user
    admin_user = User(
        username="admin",
        email="admin@datcol.com",
        fname="System",
        lname="Administrator",
        password_hash=pwd_context.hash("admin123"),
        role=["admin"],
        skills=UserSkills(
            languages=["en", "es", "fr"],
            domains=["project_management", "quality_control"],
            specializations=["admin_operations"]
        ),
        verified_languages=["en", "es", "fr"],
        is_active=True,
        is_verified=True
    )
    await admin_user.insert()
    
    # Test annotators
    annotators = [
        {
            "username": "annotator1",
            "email": "ann1@datcol.com", 
            "fname": "Alice",
            "lname": "Johnson",
            "password_hash": pwd_context.hash("password123"),
            "role": ["annotator"],
            "skills": UserSkills(
                languages=["en", "es"],
                domains=["text_annotation", "sentiment_analysis"],
                specializations=["audio_transcription"]
            ),
            "verified_languages": ["en", "es"]
        },
        {
            "username": "annotator2",
            "email": "ann2@datcol.com",
            "fname": "Bob", 
            "lname": "Smith",
            "password_hash": pwd_context.hash("password123"),
            "role": ["annotator", "validator"],
            "skills": UserSkills(
                languages=["en", "fr"],
                domains=["text_annotation", "image_labeling"],
                specializations=["data_validation"]
            ),
            "verified_languages": ["en", "fr"]
        },
        {
            "username": "validator1",
            "email": "val1@datcol.com",
            "fname": "Carol",
            "lname": "Davis",
            "password_hash": pwd_context.hash("password123"),
            "role": ["validator"],
            "skills": UserSkills(
                languages=["en", "de"],
                domains=["quality_control", "data_validation"],
                specializations=["text_annotation"]
            ),
            "verified_languages": ["en", "de"]
        }
    ]
    
    for ann_data in annotators:
        annotator = User(**ann_data)
        await annotator.insert()

async def create_sample_projects():
    """Create sample projects for testing"""
    
    # Get admin user ID
    admin = await User.find_one(User.username == "admin")
    admin_id = str(admin.id)
    
    projects_data = [
        {
            "name": "Sentiment Analysis Dataset",
            "description": "Annotate customer reviews for sentiment classification",
            "data_type": "text",
            "target_languages": ["en"],
            "annotation_requirements": [
                AnnotationRequirement(
                    type="sentiment",
                    required=True,
                    instructions="Label each review as positive, negative, or neutral"
                )
            ],
            "instructions": "Read each customer review carefully and determine the overall sentiment",
            "status": "active"
        },
        {
            "name": "Image Classification Project", 
            "description": "Label images for object detection model training",
            "data_type": "image",
            "target_languages": ["en"],
            "annotation_requirements": [
                AnnotationRequirement(
                    type="object_detection",
                    required=True,
                    instructions="Draw bounding boxes around all visible objects"
                )
            ],
            "instructions": "Identify and label all objects visible in each image",
            "status": "planning"
        },
        {
            "name": "Audio Transcription Task",
            "description": "Transcribe audio recordings for speech recognition training",
            "data_type": "audio", 
            "target_languages": ["en", "es"],
            "annotation_requirements": [
                AnnotationRequirement(
                    type="transcription",
                    required=True,
                    instructions="Transcribe the spoken content accurately"
                )
            ],
            "instructions": "Listen carefully and transcribe all spoken words",
            "status": "active"
        }
    ]
    
    for proj_data in projects_data:
        # Add quality control settings
        quality_control = QualityControl(
            validation_required=True,
            min_agreement_score=0.8,
            validation_percentage=100.0
        )
        
        project = Project(
            owner_id=admin_id,
            quality_control=quality_control,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
            total_samples=0,
            completed_samples=0,
            validated_samples=0,
            **proj_data
        )
        
        await project.insert()
        
        # Create project stats
        stats = ProjectStats(project_id=str(project.id))
        await stats.insert()
        
        # Create sample tasks for each project
        await create_sample_tasks(str(project.id), admin_id, project.data_type)

async def create_sample_tasks(project_id: str, admin_id: str, data_type: str):
    """Create sample tasks for a project"""
    import uuid
    
    task_templates = {
        "text": [
            {
                "title": "Review Sentiment Analysis",
                "content": "This product is amazing! Great quality and fast shipping.",
                "instructions": "Determine the sentiment of this customer review"
            },
            {
                "title": "Comment Classification", 
                "content": "The service was okay, nothing special but not terrible either.",
                "instructions": "Classify the sentiment as positive, negative, or neutral"
            }
        ],
        "image": [
            {
                "title": "Object Detection Task",
                "content": "sample_image_1.jpg",
                "instructions": "Identify all objects in the image"
            },
            {
                "title": "Image Labeling Task",
                "content": "sample_image_2.jpg", 
                "instructions": "Draw bounding boxes around vehicles"
            }
        ],
        "audio": [
            {
                "title": "Audio Transcription",
                "content": "sample_audio_1.wav",
                "instructions": "Transcribe the spoken content"
            },
            {
                "title": "Speech Recognition Task",
                "content": "sample_audio_2.wav",
                "instructions": "Convert speech to text accurately"
            }
        ]
    }
    
    templates = task_templates.get(data_type, task_templates["text"])
    
    for i, template in enumerate(templates):
        task = Task(
            task_id=f"task_{project_id}_{i+1}",
            title=template["title"],
            description=template["instructions"],
            task_type=f"{data_type}_annotation",
            project_id=project_id,
            sample_id=str(uuid.uuid4()),
            data_type=data_type,
            content=template["content"],
            priority="medium",
            assigned_to=[],
            instructions=template["instructions"],
            estimated_time=30,
            gold_standard=False,
            requires_validation=True,
            status="created",
            created_by=admin_id,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        await task.insert()
    
    # Create a sample batch
    batch = TaskBatch(
        batch_id=f"batch_{project_id}_1",
        name=f"Sample Batch for {data_type.title()} Project",
        description=f"Initial batch of {data_type} annotation tasks",
        project_id=project_id,
        task_type=f"{data_type}_annotation",
        priority="medium",
        auto_assign=False,
        assignment_strategy="manual",
        target_users=[],
        status="created",
        total_tasks=len(templates),
        assigned_tasks=0,
        completed_tasks=0,
        created_by=admin_id,
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow()
    )
    await batch.insert()

if __name__ == "__main__":
    asyncio.run(initialize_database())
