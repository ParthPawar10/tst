#!/usr/bin/env python3
"""
Script to populate MongoDB with initial sample data for the admin dashboard
"""
import asyncio
from datetime import datetime
from beanie import init_beanie
from motor.motor_asyncio import AsyncIOMotorClient

# Import models
from app.schemas.user import User
from app.schemas.project import Project
from app.schemas.task import Task, TaskBatch
from app.core.config import settings

async def populate_database():
    """Populate MongoDB with sample data"""
    
    # Initialize database connection
    client = AsyncIOMotorClient(settings.MONGODB_URL)
    await init_beanie(
        database=client[settings.DATABASE_NAME],
        document_models=[User, Project, Task, TaskBatch]
    )
    
    print("Connected to MongoDB. Populating with sample data...")
    
    # Clear existing data
    await User.delete_all()
    await Project.delete_all()
    await Task.delete_all()
    await TaskBatch.delete_all()
    
    # Create sample projects
    projects = [
        Project(
            name="Text Classification Project",
            description="Classify customer feedback as positive, negative, or neutral",
            owner_id="admin",
            data_type="text",
            target_languages=["en"],
            instructions="Classify each text sample based on sentiment",
            status="active",
            total_samples=500,
            completed_samples=350,
            validated_samples=300,
            deadline=datetime(2025, 12, 31, 23, 59, 59)
        ),
        Project(
            name="Image Annotation Project", 
            description="Annotate objects in product images",
            owner_id="admin",
            data_type="image",
            target_languages=["en"],
            instructions="Draw bounding boxes around products and classify categories",
            status="active", 
            total_samples=800,
            completed_samples=200,
            validated_samples=150,
            deadline=datetime(2025, 11, 30, 23, 59, 59)
        ),
        Project(
            name="Audio Transcription Project",
            description="Transcribe customer service calls", 
            owner_id="admin",
            data_type="audio",
            target_languages=["en"],
            instructions="Transcribe audio files with high accuracy",
            status="planning",
            total_samples=200,
            completed_samples=0,
            validated_samples=0,
            deadline=datetime(2025, 10, 31, 23, 59, 59)
        )
    ]
    
    for project in projects:
        await project.insert()
        print(f"Created project: {project.name}")
    
    # Create sample tasks
    tasks = [
        Task(
            task_id="task_001",
            sample_id="sample_001",
            title="Classify Customer Review #1",
            description="Classify the sentiment of this customer review",
            project_id=str(projects[0].id),
            task_type="text_classification",
            status="created",
            priority="medium",
            assigned_to="annotator1"
        ),
        Task(
            task_id="task_002",
            sample_id="sample_002", 
            title="Classify Customer Review #2", 
            description="Classify the sentiment of this customer review",
            project_id=str(projects[0].id),
            task_type="text_classification",
            status="in_progress",
            priority="high",
            assigned_to="annotator2"
        ),
        Task(
            task_id="task_003",
            sample_id="sample_003",
            title="Annotate Product Image #1",
            description="Draw bounding boxes around products in this image", 
            project_id=str(projects[1].id),
            task_type="image_annotation",
            status="completed",
            priority="medium",
            assigned_to="annotator3"
        )
    ]
    
    for task in tasks:
        await task.insert()
        print(f"Created task: {task.title}")
    
    # Create sample batches
    batches = [
        TaskBatch(
            batch_id="batch_001",
            name="Customer Reviews Batch 1",
            description="First batch of customer reviews for sentiment classification",
            project_id=str(projects[0].id),
            task_type="text_classification",
            status="active",
            total_tasks=100,
            completed_tasks=75,
            priority="high",
            deadline=datetime(2025, 9, 15, 23, 59, 59)
        ),
        TaskBatch(
            batch_id="batch_002", 
            name="Product Images Batch 1",
            description="E-commerce product images for object detection", 
            project_id=str(projects[1].id),
            task_type="image_annotation",
            status="active",
            total_tasks=200,
            completed_tasks=50,
            priority="medium",
            deadline=datetime(2025, 9, 25, 23, 59, 59)
        ),
        TaskBatch(
            batch_id="batch_003",
            name="Audio Transcription Batch 1",
            description="Customer service call recordings for transcription",
            project_id=str(projects[2].id),
            task_type="audio_transcription", 
            status="created",
            total_tasks=50,
            completed_tasks=0,
            priority="low",
            deadline=datetime(2025, 10, 15, 23, 59, 59)
        )
    ]
    
    for batch in batches:
        await batch.insert()
        print(f"Created batch: {batch.name}")
    
    print(f"Database populated successfully!")
    print(f"- Created {len(projects)} projects")
    print(f"- Created {len(tasks)} tasks")  
    print(f"- Created {len(batches)} batches")
    
    client.close()

if __name__ == "__main__":
    asyncio.run(populate_database())
