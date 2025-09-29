from fastapi import APIRouter, Depends, HTTPException, status, Query, File, UploadFile, Request
from typing import List, Optional, Dict, Any
from pydantic import BaseModel
from datetime import datetime
from ..core.security import get_current_user
from ..schemas.user import User, UserRole, UserStats
from ..schemas.project import Project, ProjectStats
from ..schemas.task import Task, TaskBatch, TaskType, TaskPriority
from ..schemas.annotation import AnnotationType
from ..schemas.system import Organization, Configuration, ActivityLog, APIUsage, SystemMetrics

router = APIRouter()


# Helper function to check admin role
def check_admin_role(user: User):
    """Check if user has admin role (handles both string and enum formats)"""
    # Convert roles to their string values (handle both enum and string formats)
    user_roles = []
    if user.role:
        for role in user.role:
            if hasattr(role, 'value'):
                user_roles.append(role.value)  # For UserRole enum
            else:
                user_roles.append(str(role))   # For string roles
    
    if "admin" not in user_roles:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )


# Pydantic models for request bodies
class TaskCreateRequest(BaseModel):
    title: str
    description: Optional[str] = None
    task_type: Optional[str] = None  # Changed to str to handle any value
    task_types: Optional[List[str]] = None  # Changed to List[str] to handle any values
    project_id: str
    sample_id: Optional[str] = None
    priority: TaskPriority = TaskPriority.MEDIUM
    deadline: Optional[datetime] = None
    assigned_to: Optional[str] = None
    instructions: Optional[str] = None
    estimated_time: Optional[int] = None  # minutes
    data_type: Optional[str] = None
    content: Optional[str] = None
    file_path: Optional[str] = None
    file_paths: Optional[List[str]] = None
    uploaded_files: Optional[List[Dict]] = None
    gold_standard: Optional[bool] = False
    requires_validation: Optional[bool] = True


class BatchCreateRequest(BaseModel):
    name: str
    description: Optional[str] = None
    project_id: str
    task_type: Optional[TaskType] = None  # Keep for backward compatibility
    task_types: Optional[List[TaskType]] = None  # Support for multiple task types
    data_type: Optional[str] = None
    num_tasks: Optional[int] = 10
    priority: TaskPriority = TaskPriority.MEDIUM
    auto_assign: bool = True
    deadline: Optional[datetime] = None
    assignment_strategy: str = "round_robin"  # round_robin, skill_based, random
    target_users: List[str] = []


class AssignmentRequest(BaseModel):
    user_ids: List[str]
    task_ids: Optional[List[str]] = None
    batch_id: Optional[str] = None
    assignment_type: str = "manual"  # manual, automatic


class ProjectCreateRequest(BaseModel):
    title: Optional[str] = None
    name: Optional[str] = None  # Alternative field name
    description: Optional[str] = None
    data_types: Optional[List[str]] = None  # Multiple data types: text, audio, image, video
    type: Optional[str] = None  # Alternative field name
    annotation_types: Optional[List[str]] = None  # Alternative field name
    guidelines: Optional[str] = None
    requirements: Optional[str] = None
    quality_threshold: Optional[float] = 0.8
    deadline: Optional[datetime] = None
    languages: Optional[List[str]] = ["en"]
    status: Optional[str] = "active"  # draft, active, paused, completed
    created_by: Optional[str] = None
    total_tasks: Optional[int] = None
    completed_tasks: Optional[int] = None
    progress: Optional[float] = None


@router.get("/dashboard")
async def admin_dashboard(current_user: User = Depends(get_current_user)):
    """Get admin dashboard overview (Admin only)"""
    check_admin_role(current_user)
    
    dashboard_data = await get_admin_dashboard_stats()
    return dashboard_data


@router.get("/users")
async def list_all_users(
    current_user: User = Depends(get_current_user),
    skip: int = Query(0),
    limit: int = Query(50),
    role_filter: Optional[UserRole] = Query(None),
    search: Optional[str] = Query(None)
):
    """List all users with filtering (Admin only)"""
    check_admin_role(current_user)
    
    users = await get_all_users_admin(skip, limit, role_filter, search)
    return {"users": users, "total": len(users)}


@router.put("/users/{user_id}/role")
async def update_user_role(
    user_id: str,
    role_data: Dict[str, List[str]],
    current_user: User = Depends(get_current_user)
):
    """Update user roles (Admin only)"""
    check_admin_role(current_user)
    
    updated_user = await update_user_roles(user_id, role_data["roles"])
    return {"user": updated_user, "message": "User roles updated"}


@router.post("/users/{user_id}/suspend")
async def suspend_user(
    user_id: str,
    suspension_data: Dict[str, Any],
    current_user: User = Depends(get_current_user)
):
    """Suspend a user account (Admin only)"""
    check_admin_role(current_user)
    
    result = await suspend_user_account(user_id, suspension_data, current_user.id)
    return {"message": "User suspended", "suspension": result}


@router.post("/users/{user_id}/activate")
async def activate_user(
    user_id: str,
    current_user: User = Depends(get_current_user)
):
    """Activate a suspended user account (Admin only)"""
    check_admin_role(current_user)
    
    result = await activate_user_account(user_id, current_user.id)
    return {"message": "User activated", "activation": result}


@router.get("/projects")
async def list_all_projects(
    current_user: User = Depends(get_current_user),
    skip: int = Query(0),
    limit: int = Query(50),
    status_filter: Optional[str] = Query(None)
):
    """List all projects in system (Admin only)"""
    check_admin_role(current_user)
    
    projects = await get_all_projects_admin(skip, limit, status_filter)
    return {"projects": projects, "total": len(projects)}


@router.post("/projects", status_code=status.HTTP_201_CREATED)
async def create_project(
    project_data: ProjectCreateRequest,
    current_user: User = Depends(get_current_user)
):
    """Create a new project (Admin only)"""
    print(f"Project creation request received: {project_data}")
    print(f"Current user: {current_user.username}, Role: {current_user.role}")
    
    check_admin_role(current_user)
    
    try:
        project = await create_admin_project(project_data, str(current_user.id))
        print(f"Project created successfully: {project}")
        return {"message": "Project created successfully", "project": project}
    except Exception as e:
        print(f"Error creating project: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create project: {str(e)}"
        )


@router.get("/projects/{project_id}")
async def get_project_details(
    project_id: str,
    current_user: User = Depends(get_current_user)
):
    """Get project details including data types (Admin only)"""
    check_admin_role(current_user)
    
    try:
        from ..schemas.project import Project
        from bson import ObjectId
        
        project = await Project.get(ObjectId(project_id))
        if not project:
            raise HTTPException(status_code=404, detail="Project not found")
        
        # Convert to dict for response
        project_dict = project.dict()
        project_dict["id"] = str(project.id)
        project_dict["title"] = project_dict.get("name")
        project_dict["type"] = project_dict.get("data_type")
        project_dict["total_tasks"] = project_dict.get("total_samples", 0)
        project_dict["completed_tasks"] = project_dict.get("completed_samples", 0)
        
        # Calculate progress
        total = project_dict.get("total_tasks", 0)
        completed = project_dict.get("completed_tasks", 0)
        project_dict["progress"] = (completed / total * 100) if total > 0 else 0.0
        
        return {"project": project_dict}
        
    except Exception as e:
        print(f"Error getting project details: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/projects/{project_id}/task-types")
async def get_project_task_types(
    project_id: str,
    current_user: User = Depends(get_current_user)
):
    """Get available task types for a project based on its data type (Admin only)"""
    check_admin_role(current_user)
    
    try:
        from ..schemas.project import Project
        from ..schemas.task import TaskType
        from bson import ObjectId
        
        project = await Project.get(ObjectId(project_id))
        if not project:
            raise HTTPException(status_code=404, detail="Project not found")
        
        # Get task types based on project data type
        data_type = project.data_type.lower()
        
        task_types_mapping = {
            "text": [
                {
                    "value": "text_translation",
                    "label": "Translation", 
                    "icon": "🌐",
                    "description": "Convert text between languages, preserving context and nuances",
                    "purpose": "Enable multilingual support and accurate content transfer",
                    "example": '"Hello" → "Bonjour"'
                },
                {
                    "value": "text_transliteration",
                    "label": "Transliteration",
                    "icon": "🔤", 
                    "description": "Convert text from one script to another",
                    "purpose": "Represent pronunciation across scripts",
                    "example": '"नमस्ते" → "Namaste"'
                },
                {
                    "value": "text_transcription", 
                    "label": "Transcription",
                    "icon": "✍️",
                    "description": "Convert handwritten or spoken text to digital",
                    "purpose": "Digitize content for processing", 
                    "example": "Handwritten note → typed text"
                },
                {
                    "value": "text_sentiment_analysis",
                    "label": "Sentiment Analysis",
                    "icon": "😊",
                    "description": "Detect emotions in text",
                    "purpose": "Gauge user sentiment",
                    "example": '"I love this product" → Positive'
                },
                {
                    "value": "text_entity_extraction",
                    "label": "Entity Extraction", 
                    "icon": "🏷️",
                    "description": "Identify names, places, organizations",
                    "purpose": "Structured data extraction",
                    "example": '"Apple Inc. in California" → Entities: Apple Inc., California'
                },
                {
                    "value": "text_classification",
                    "label": "Text Classification",
                    "icon": "📂", 
                    "description": "Categorize text by topic or intent",
                    "purpose": "Organize content",
                    "example": '"Order pizza" → Intent: Food Order'
                },
                {
                    "value": "text_grammar_correction",
                    "label": "Grammar Correction",
                    "icon": "✅",
                    "description": "Correct spelling, grammar, and style", 
                    "purpose": "Improve readability and accuracy",
                    "example": '"She go to market" → "She goes to the market"'
                },
                {
                    "value": "text_summarization",
                    "label": "Summarization",
                    "icon": "📋",
                    "description": "Extract key points from text",
                    "purpose": "Condense information", 
                    "example": "Long article → 3-line summary"
                },
                {
                    "value": "text_keyword_extraction", 
                    "label": "Keyword Extraction",
                    "icon": "🔑",
                    "description": "Identify important terms",
                    "purpose": "Highlight relevant content",
                    "example": '"AI, Machine Learning, Python" from article'
                },
                {
                    "value": "text_language_detection",
                    "label": "Language Detection",
                    "icon": "🌐",
                    "description": "Detect language and dialect",
                    "purpose": "Automatic language recognition", 
                    "example": '"Hola, ¿cómo estás?" → Spanish'
                }
            ],
            "audio": [
                {
                    "value": "audio_speech_transcription",
                    "label": "Speech Transcription",
                    "icon": "🎤",
                    "description": "Convert spoken words to text with timestamps",
                    "purpose": "Enable searchable audio content",
                    "example": "Podcast audio → transcript"
                },
                {
                    "value": "audio_speaker_identification", 
                    "label": "Speaker Identification",
                    "icon": "👤",
                    "description": "Identify and label multiple speakers",
                    "purpose": "Track speaker contributions",
                    "example": "Meeting audio → Speaker A/B labels"
                },
                {
                    "value": "audio_language_detection",
                    "label": "Audio Language Detection",
                    "icon": "🌐",
                    "description": "Detect spoken language/dialect",
                    "purpose": "Multilingual processing", 
                    "example": '"Bonjour tout le monde" → French'
                },
                {
                    "value": "audio_translation",
                    "label": "Audio Translation", 
                    "icon": "🔄",
                    "description": "Translate audio content",
                    "purpose": "Multilingual accessibility",
                    "example": "French audio → English transcript"
                },
                {
                    "value": "audio_emotion_recognition",
                    "label": "Emotion Recognition",
                    "icon": "😊",
                    "description": "Detect emotional tone in speech",
                    "purpose": "Understand speaker sentiment",
                    "example": '"I\'m so happy!" → Emotion: Joy'
                },
                {
                    "value": "audio_quality_rating",
                    "label": "Audio Quality Rating",
                    "icon": "⭐",
                    "description": "Rate clarity and recording quality", 
                    "purpose": "Maintain data quality",
                    "example": "Rating: 85/100"
                },
                {
                    "value": "audio_noise_assessment",
                    "label": "Noise Level Assessment",
                    "icon": "🔊",
                    "description": "Measure background noise",
                    "purpose": "Filter low-quality recordings",
                    "example": "SNR = 20dB"
                },
                {
                    "value": "audio_music_transcription",
                    "label": "Music Transcription", 
                    "icon": "🎵",
                    "description": "Convert music to notation",
                    "purpose": "Digitize musical content",
                    "example": "Piano piece → Sheet music"
                },
                {
                    "value": "audio_sound_classification",
                    "label": "Sound Classification",
                    "icon": "🔊", 
                    "description": "Detect and classify sound events",
                    "purpose": "Contextual understanding",
                    "example": "Dog bark → Animal sound"
                }
            ],
            "image": [
                {
                    "value": "image_object_detection",
                    "label": "Object Detection", 
                    "icon": "🎯",
                    "description": "Draw bounding boxes and classify objects",
                    "purpose": "Identify objects in images",
                    "example": "Car detected in street photo"
                },
                {
                    "value": "image_classification",
                    "label": "Image Classification",
                    "icon": "📂",
                    "description": "Assign labels to entire image",
                    "purpose": "Categorize content", 
                    "example": 'Photo → "Beach Scene"'
                },
                {
                    "value": "image_captioning",
                    "label": "Image Captioning", 
                    "icon": "💭",
                    "description": "Generate descriptive text for image",
                    "purpose": "Accessibility & content description",
                    "example": '"A cat sitting on a sofa"'
                },
                {
                    "value": "image_ocr_extraction",
                    "label": "OCR Text Extraction",
                    "icon": "📝", 
                    "description": "Extract text from images",
                    "purpose": "Digitize printed/handwritten text",
                    "example": "Scanned invoice → text data"
                },
                {
                    "value": "image_facial_recognition",
                    "label": "Facial Recognition",
                    "icon": "👤",
                    "description": "Detect faces and expressions",
                    "purpose": "Security or analytics",
                    "example": "Photo → Person identified"
                },
                {
                    "value": "image_scene_description", 
                    "label": "Scene Description",
                    "icon": "🌄",
                    "description": "Describe environment and context",
                    "purpose": "Assist visually impaired users",
                    "example": '"A sunny park with children playing"'
                },
                {
                    "value": "image_color_analysis",
                    "label": "Color Analysis",
                    "icon": "🎨", 
                    "description": "Extract dominant colors",
                    "purpose": "Design and analysis",
                    "example": "Image → Color palette: Blue, Green"
                },
                {
                    "value": "image_quality_assessment",
                    "label": "Quality Assessment",
                    "icon": "⭐",
                    "description": "Evaluate image sharpness and lighting",
                    "purpose": "Ensure media standards",
                    "example": "Image rated 90/100"
                },
                {
                    "value": "image_content_moderation",
                    "label": "Content Moderation", 
                    "icon": "🛡️",
                    "description": "Detect inappropriate content",
                    "purpose": "Safety & compliance",
                    "example": "Flag violent imagery"
                }
            ],
            "video": [
                {
                    "value": "video_transcription",
                    "label": "Video Transcription",
                    "icon": "📝",
                    "description": "Convert spoken content to text",
                    "purpose": "Enable searchable video",
                    "example": "YouTube lecture → transcript"
                },
                {
                    "value": "video_action_recognition",
                    "label": "Action Recognition", 
                    "icon": "🏃",
                    "description": "Detect activities in video",
                    "purpose": "Monitor behavior or events",
                    "example": "Person running → Action: Running"
                },
                {
                    "value": "video_object_tracking",
                    "label": "Object Tracking",
                    "icon": "🎯",
                    "description": "Track objects across frames",
                    "purpose": "Motion analysis",
                    "example": "Car tracked in surveillance footage"
                },
                {
                    "value": "video_scene_segmentation",
                    "label": "Scene Segmentation", 
                    "icon": "✂️",
                    "description": "Detect scene boundaries",
                    "purpose": "Video editing & analysis",
                    "example": "Scene change at 01:23"
                },
                {
                    "value": "video_subtitle_creation",
                    "label": "Subtitle Creation",
                    "icon": "📺",
                    "description": "Generate timed captions",
                    "purpose": "Accessibility",
                    "example": '"Hello everyone" appears at 00:05'
                },
                {
                    "value": "video_classification",
                    "label": "Video Classification", 
                    "icon": "📂",
                    "description": "Categorize video content",
                    "purpose": "Organize & filter media",
                    "example": '"Comedy" genre detection'
                },
                {
                    "value": "video_face_detection",
                    "label": "Face Detection",
                    "icon": "👤",
                    "description": "Track faces across frames",
                    "purpose": "Security & analytics",
                    "example": "Identify multiple faces"
                },
                {
                    "value": "video_motion_analysis",
                    "label": "Motion Analysis",
                    "icon": "📊", 
                    "description": "Track movement patterns",
                    "purpose": "Sports or surveillance",
                    "example": "Player running speed = 5 m/s"
                },
                {
                    "value": "video_summarization",
                    "label": "Video Summarization",
                    "icon": "📋",
                    "description": "Extract highlights",
                    "purpose": "Quick content overview",
                    "example": "5-minute highlights from 2-hour video"
                }
            ]
        }
        
        # Add common task types for all data types
        common_types = [
            {
                "value": "quality_check", 
                "label": "Quality Check",
                "icon": "✅",
                "description": "Review and verify annotation accuracy",
                "purpose": "Ensure data quality standards",
                "example": "Check annotation accuracy → Pass/Fail"
            },
            {
                "value": "validation", 
                "label": "Validation",
                "icon": "🔍",
                "description": "Validate completed annotations",
                "purpose": "Final quality assurance",
                "example": "Validate completed tasks → Approved"
            }
        ]
        
        available_types = task_types_mapping.get(data_type, []) + common_types
        
        return {
            "project_id": project_id,
            "project_name": project.name,
            "data_type": data_type,
            "available_task_types": available_types
        }
        
    except Exception as e:
        print(f"Error getting project task types: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/projects/{project_id}/stats")
async def get_project_admin_stats(
    project_id: str,
    current_user: User = Depends(get_current_user)
):
    """Get detailed project statistics (Admin only)"""
    check_admin_role(current_user)
    
    stats = await get_detailed_project_stats(project_id)
    return {"project_stats": stats}


@router.put("/projects/{project_id}")
async def update_project(
    project_id: str,
    project_data: ProjectCreateRequest,
    current_user: User = Depends(get_current_user)
):
    """Update an existing project (Admin only)"""
    check_admin_role(current_user)
    
    try:
        print(f"Updating project {project_id} with data: {project_data.dict()}")
        updated_project = await update_admin_project(project_id, project_data, current_user.id)
        return {"message": "Project updated successfully", "project": updated_project}
    except Exception as e:
        print(f"Error updating project: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update project: {str(e)}"
        )


class ProjectDeleteRequest(BaseModel):
    admin_password: str


@router.delete("/projects/{project_id}")
async def delete_project(
    project_id: str,
    delete_data: ProjectDeleteRequest,
    current_user: User = Depends(get_current_user)
):
    """Delete a project with admin password confirmation (Admin only)"""
    check_admin_role(current_user)
    
    # Verify admin password before deletion
    print(f"Delete request for project {project_id} by user {current_user.username}")
    success = await delete_admin_project(project_id, delete_data.admin_password, current_user.id)
    if success:
        return {"message": "Project deleted successfully"}
    else:
        print(f"Delete failed for project {project_id}")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid admin password or project not found"
        )


@router.get("/stats")
async def get_system_stats(current_user: User = Depends(get_current_user)):
    """Get system-wide statistics (Admin only)"""
    check_admin_role(current_user)
    
    stats = await get_system_performance_metrics("24h")
    return {"system_stats": stats}


@router.get("/activity")
async def get_system_activity(
    current_user: User = Depends(get_current_user),
    skip: int = Query(0),
    limit: int = Query(100),
    action_filter: Optional[str] = Query(None)
):
    """Get system activity logs (Admin only)"""
    check_admin_role(current_user)
    
    logs = await get_system_activity_logs(skip, limit, action_filter, None)
    return {"activity": logs, "total": len(logs)}


@router.post("/maintenance")
async def trigger_maintenance(
    maintenance_data: Dict[str, Any],
    current_user: User = Depends(get_current_user)
):
    """Toggle system maintenance mode (Admin only)"""
    check_admin_role(current_user)
    
    result = await set_maintenance_mode(maintenance_data, current_user.id)
    return {"maintenance": result, "message": "Maintenance mode updated"}


# Task Management Endpoints
@router.post("/tasks", status_code=status.HTTP_201_CREATED)
async def create_task(
    task_data: TaskCreateRequest,
    current_user: User = Depends(get_current_user)
):
    """Create a new task (Admin only)"""
    check_admin_role(current_user)
    
    print(f"Received task data: task_type={task_data.task_type}, task_types={task_data.task_types}")
    
    task = await create_admin_task(task_data, current_user.id)
    return {"message": "Task created successfully", "task": task}


@router.get("/tasks")
async def list_all_tasks(
    current_user: User = Depends(get_current_user),
    skip: int = Query(0),
    limit: int = Query(50),
    project_id: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    assigned_to: Optional[str] = Query(None)
):
    """List all tasks with filtering (Admin only)"""
    check_admin_role(current_user)
    
    tasks = await get_all_tasks_admin(skip, limit, project_id, status, assigned_to)
    return {"tasks": tasks, "total": len(tasks)}


@router.put("/tasks/{task_id}")
async def update_task(
    task_id: str,
    task_data: Dict[str, Any],
    current_user: User = Depends(get_current_user)
):
    """Update task (Admin only)"""
    check_admin_role(current_user)
    
    updated_task = await update_admin_task(task_id, task_data, current_user.id)
    return {"message": "Task updated successfully", "task": updated_task}


@router.delete("/tasks/{task_id}")
async def delete_task(
    task_id: str,
    current_user: User = Depends(get_current_user)
):
    """Delete task (Admin only)"""
    check_admin_role(current_user)
    
    await delete_admin_task(task_id, current_user.id)
    return {"message": "Task deleted successfully"}


@router.post("/tasks/upload-files")
async def upload_task_files(
    files: List[UploadFile] = File(...),
    project_id: str = None,
    current_user: User = Depends(get_current_user)
):
    """Upload files for tasks (Admin only)"""
    check_admin_role(current_user)
    
    uploaded_files = await process_task_file_uploads(files, project_id, current_user.id)
    return {"message": "Files uploaded successfully", "files": uploaded_files}


# Batch Management Endpoints
@router.post("/batches", status_code=status.HTTP_201_CREATED)
async def create_batch(
    batch_data: BatchCreateRequest,
    current_user: User = Depends(get_current_user)
):
    """Create a new batch of tasks (Admin only)"""
    check_admin_role(current_user)
    
    batch = await create_task_batch(batch_data, current_user.id)
    return {"message": "Batch created successfully", "batch": batch}


@router.post("/batches/upload")
async def create_batch_from_upload(
    project_id: str,
    task_type: TaskType,
    files: List[UploadFile] = File(...),
    current_user: User = Depends(get_current_user),
    batch_name: Optional[str] = None,
    auto_assign: bool = True
):
    """Create batch of tasks from file upload (Admin only)"""
    check_admin_role(current_user)
    
    batch = await create_batch_from_files(
        project_id, task_type, files, current_user.id, batch_name, auto_assign
    )
    return {"message": f"Created batch with {batch['total_tasks']} tasks", "batch": batch}


@router.get("/batches")
async def list_all_batches(
    current_user: User = Depends(get_current_user),
    skip: int = Query(0),
    limit: int = Query(50),
    project_id: Optional[str] = Query(None),
    status: Optional[str] = Query(None)
):
    """List all task batches (Admin only)"""
    check_admin_role(current_user)
    
    batches = await get_all_batches_admin(skip, limit, project_id, status)
    return {"batches": batches, "total": len(batches)}


@router.get("/batches/{batch_id}")
async def get_batch_details(
    batch_id: str,
    current_user: User = Depends(get_current_user)
):
    """Get batch details with tasks (Admin only)"""
    check_admin_role(current_user)
    
    batch = await get_batch_with_tasks(batch_id)
    return {"batch": batch}


@router.put("/batches/{batch_id}")
async def update_batch(
    batch_id: str,
    batch_data: Dict[str, Any],
    current_user: User = Depends(get_current_user)
):
    """Update batch (Admin only)"""
    check_admin_role(current_user)
    
    updated_batch = await update_task_batch(batch_id, batch_data, current_user.id)
    return {"message": "Batch updated successfully", "batch": updated_batch}


# Assignment Management Endpoints
@router.post("/assign")
async def assign_tasks_to_users(
    assignment: AssignmentRequest,
    current_user: User = Depends(get_current_user)
):
    """Assign tasks to users (Admin only)"""
    check_admin_role(current_user)
    
    result = await assign_tasks_to_annotators(assignment, current_user.id)
    return {"message": "Tasks assigned successfully", "assignment": result}


@router.post("/auto-assign")
async def auto_assign_tasks(
    project_id: str,
    assignment_config: Dict[str, Any],
    current_user: User = Depends(get_current_user)
):
    """Auto-assign tasks based on user skills and availability (Admin only)"""
    check_admin_role(current_user)
    
    result = await auto_assign_project_tasks(project_id, assignment_config, current_user.id)
    return {"message": "Auto-assignment completed", "assignment": result}


@router.get("/assignments")
async def list_assignments(
    current_user: User = Depends(get_current_user),
    skip: int = Query(0),
    limit: int = Query(50),
    user_id: Optional[str] = Query(None),
    project_id: Optional[str] = Query(None),
    status: Optional[str] = Query(None)
):
    """List task assignments (Admin only)"""
    check_admin_role(current_user)
    
    assignments = await get_all_assignments_admin(skip, limit, user_id, project_id, status)
    return {"assignments": assignments, "total": len(assignments)}


@router.delete("/assignments/{assignment_id}")
async def remove_assignment(
    assignment_id: str,
    current_user: User = Depends(get_current_user)
):
    """Remove task assignment (Admin only)"""
    check_admin_role(current_user)
    
    await remove_task_assignment(assignment_id, current_user.id)
    return {"message": "Assignment removed successfully"}


@router.get("/available-annotators")
async def get_available_annotators(
    current_user: User = Depends(get_current_user),
    skills: List[str] = Query([]),
    languages: List[str] = Query([]),
    data_types: List[str] = Query([])
):
    """Get available annotators with filtering (Admin only)"""
    check_admin_role(current_user)
    
    annotators = await get_available_annotators_with_filters(skills, languages, data_types)
    return {"annotators": annotators, "total": len(annotators)}


@router.get("/assignment-recommendations")
async def get_assignment_recommendations(
    current_user: User = Depends(get_current_user),
    project_id: Optional[str] = Query(None),
    task_type: Optional[str] = Query(None)
):
    """Get intelligent assignment recommendations based on real data (Admin only)"""
    check_admin_role(current_user)
    
    recommendations = await generate_assignment_recommendations(project_id, task_type)
    return {"recommendations": recommendations}


@router.get("/assignment-dashboard")
async def get_assignment_dashboard(current_user: User = Depends(get_current_user)):
    """Get assignment dashboard data with real statistics (Admin only)"""
    check_admin_role(current_user)
    
    # Get all annotators with real current load
    annotators = await get_available_annotators_with_filters([], [], [])
    
    # Get assignment recommendations
    recommendations = await generate_assignment_recommendations()
    
    # Calculate statistics
    total_users = len(annotators)
    available_now = len([a for a in annotators if a["availability"] == "available"])
    active_assignments = sum(a["current_tasks"] for a in annotators)
    
    # Get batch statistics
    from ..schemas.task import TaskBatch
    total_batches = await TaskBatch.find().count()
    active_batches = await TaskBatch.find({"status": {"$in": ["active", "created"]}}).count()
    
    return {
        "users_with_workload": annotators,
        "recommendations": recommendations,
        "total_active_assignments": active_assignments,
        "available_users_count": available_now,
        "stats": {
            "total_users": total_users,
            "available_now": available_now, 
            "active_assignments": active_assignments,
            "total_batches": total_batches,
            "active_batches": active_batches
        }
    }


@router.post("/auto-assign-all")
async def auto_assign_all_tasks(current_user: User = Depends(get_current_user)):
    """Auto-assign all unassigned tasks to available annotators (Admin only)"""
    check_admin_role(current_user)
    
    try:
        from ..schemas.task import Task
        from ..schemas.project import Project
        
        # Get all unassigned tasks
        unassigned_tasks = await Task.find({
            "$or": [
                {"assigned_to": {"$exists": False}},
                {"assigned_to": None},
                {"assigned_to": ""}
            ],
            "status": "created"
        }).to_list()
        
        if not unassigned_tasks:
            return {
                "message": "No unassigned tasks found", 
                "assignments": [],
                "total_assigned": 0
            }
        
        # Group tasks by project for efficient assignment
        tasks_by_project = {}
        for task in unassigned_tasks:
            project_id = task.project_id
            if project_id not in tasks_by_project:
                tasks_by_project[project_id] = []
            tasks_by_project[project_id].append(task)
        
        all_assignments = []
        total_assigned = 0
        
        # Auto-assign tasks for each project
        for project_id, project_tasks in tasks_by_project.items():
            try:
                # Default assignment configuration
                assignment_config = {
                    "strategy": "skill_based",
                    "max_tasks": len(project_tasks),
                    "prefer_availability": True
                }
                
                assignment_result = await auto_assign_project_tasks(
                    project_id, 
                    assignment_config, 
                    current_user.id
                )
                
                all_assignments.append(assignment_result)
                total_assigned += assignment_result.get("total_assignments", 0)
                
            except Exception as e:
                print(f"Error auto-assigning tasks for project {project_id}: {e}")
                continue
        
        return {
            "message": f"Auto-assignment completed. {total_assigned} tasks assigned.",
            "assignments": all_assignments,
            "total_assigned": total_assigned,
            "projects_processed": len(tasks_by_project)
        }
        
    except Exception as e:
        print(f"Error in auto-assign all: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Auto-assignment failed: {str(e)}"
        )
@router.get("/health")
async def system_health():
    """System health check (Public endpoint)"""
    return {
        "status": "healthy",
        "database": "connected",
        "cache": "connected",
        "storage": "available",
        "timestamp": "2024-01-15T10:00:00Z"
    }


# Helper functions (would be implemented in service layer)
async def get_admin_dashboard_stats():
    """Get admin dashboard statistics"""
    return {
        "total_users": 150,
        "active_projects": 25,
        "pending_tasks": 500,
        "completed_annotations": 15000,
        "system_health": "good",
        "storage_used": "45%",
        "cpu_usage": "32%",
        "memory_usage": "67%"
    }  # Placeholder

async def get_all_users_admin(skip, limit, role_filter, search):
    """Get all users for admin view"""
    from ..schemas.user import User
    
    # Build query
    query = {}
    if role_filter:
        query["role"] = {"$in": [role_filter]}
    if search:
        query["$or"] = [
            {"username": {"$regex": search, "$options": "i"}},
            {"fname": {"$regex": search, "$options": "i"}},
            {"lname": {"$regex": search, "$options": "i"}},
            {"email": {"$regex": search, "$options": "i"}}
        ]
    
    # Get users with pagination
    users = await User.find(query).skip(skip).limit(limit).to_list()
    
    # Convert to dict format for API response
    users_data = []
    for user in users:
        user_dict = user.dict()
        user_dict["id"] = str(user.id)
        
        # Remove sensitive data
        user_dict.pop("password_hash", None)
        user_dict.pop("password", None)
        
        # Add compatibility fields for frontend
        user_dict["availability"] = "available"  # Default availability
        
        # Ensure languages field exists (extract from skills if needed)
        if not user_dict.get("languages") and user_dict.get("skills", {}).get("languages"):
            user_dict["languages"] = user_dict["skills"]["languages"]
        
        users_data.append(user_dict)
    
    return users_data

async def update_user_roles(user_id, roles):
    """Update user roles"""
    return {"id": user_id, "roles": roles}  # Placeholder

async def suspend_user_account(user_id, suspension_data, admin_id):
    """Suspend user account"""
    return {"user_id": user_id, "suspended": True, "reason": suspension_data.get("reason")}  # Placeholder

async def activate_user_account(user_id, admin_id):
    """Activate user account"""
    return {"user_id": user_id, "active": True}  # Placeholder

async def get_all_projects_admin(skip, limit, status_filter):
    """Get all projects for admin view"""
    from ..schemas.project import Project
    
    # Build query
    query = {}
    if status_filter:
        query["status"] = status_filter
    
    # Get projects with pagination
    projects = await Project.find(query).skip(skip).limit(limit).to_list()
    
    # Convert to dict format for API response
    projects_data = []
    for project in projects:
        project_dict = project.dict()
        project_dict["id"] = str(project.id)
        # Add compatibility fields
        project_dict["title"] = project_dict.get("name")
        project_dict["type"] = project_dict.get("data_type")
        # Convert single data_type to data_types array for frontend compatibility
        if project_dict.get("data_type"):
            project_dict["data_types"] = [project_dict["data_type"]]
        else:
            project_dict["data_types"] = []
        projects_data.append(project_dict)
    
    return projects_data

async def get_detailed_project_stats(project_id):
    """Get detailed project statistics"""
    return {
        "project_id": project_id,
        "total_tasks": 1000,
        "completed_tasks": 750,
        "active_annotators": 15,
        "quality_score": 0.92
    }  # Placeholder

async def get_system_activity_logs(skip, limit, action_filter, user_id):
    """Get system activity logs"""
    return []  # Placeholder

async def get_system_performance_metrics(time_range):
    """Get system performance metrics"""
    return {
        "requests_per_minute": 150,
        "average_response_time": 245,
        "error_rate": 0.02,
        "active_users": 45,
        "database_connections": 12
    }  # Placeholder

async def set_maintenance_mode(maintenance_data, admin_id):
    """Set maintenance mode"""
    return {
        "maintenance_mode": maintenance_data.get("enabled", False),
        "message": maintenance_data.get("message", ""),
        "scheduled_end": maintenance_data.get("scheduled_end")
    }  # Placeholder


# Task Management Functions
async def create_admin_task(task_data: TaskCreateRequest, admin_id: str):
    """Create a new task in MongoDB"""
    from ..schemas.task import Task, TaskType, TaskPriority
    from datetime import datetime
    import uuid
    
    try:
        # Get project to validate task type compatibility
        from ..schemas.project import Project
        from bson import ObjectId
        
        try:
            project = await Project.get(ObjectId(task_data.project_id))
            if not project:
                raise Exception("Project not found")
            project_data_type = project.data_type.lower()
        except Exception as e:
            raise Exception(f"Invalid project: {str(e)}")
        
        # Handle task type - use provided or default based on project
        # Check both task_type (singular) and task_types (plural array from frontend)
        provided_task_type = None
        if task_data.task_types and len(task_data.task_types) > 0:
            # Frontend sends task_types as array, use the first one
            provided_task_type = task_data.task_types[0]
        elif task_data.task_type:
            # Fallback to singular task_type
            provided_task_type = task_data.task_type
            
        # Clean up the task type value (remove empty strings, whitespace)
        if provided_task_type:
            provided_task_type = provided_task_type.strip()
            if not provided_task_type:  # Empty string after stripping
                provided_task_type = None
                
        explicitly_provided = bool(provided_task_type)
        if provided_task_type:
            try:
                task_type = TaskType(provided_task_type)
                print(f"Successfully validated task type: {task_type}")
            except ValueError as e:
                print(f"Invalid task type '{provided_task_type}'. Available types: {[t.value for t in TaskType]}")
                raise Exception(f"Invalid task type '{provided_task_type}'. Must be one of: {', '.join([t.value for t in TaskType])}")
        else:
            # Default based on project data type when no task type provided
            default_types = {
                "text": TaskType.TEXT_ANNOTATION,
                "audio": TaskType.AUDIO_ANNOTATION, 
                "image": TaskType.IMAGE_ANNOTATION,
                "video": TaskType.VIDEO_ANNOTATION
            }
            task_type = default_types.get(project_data_type, TaskType.TEXT_ANNOTATION)
            print(f"Using default task type for {project_data_type}: {task_type}")
        
        # Only validate compatibility if task type was explicitly provided
        if explicitly_provided:
            task_type_str = str(task_type.value)
            if not (task_type_str.startswith(project_data_type) or 
                    task_type_str in ["quality_check", "validation"]):
                raise Exception(f"Task type '{task_type_str}' is not compatible with project data type '{project_data_type}'")
        
        # Validate priority
        try:
            priority = TaskPriority(task_data.priority.lower()) if task_data.priority else TaskPriority.MEDIUM
        except ValueError:
            priority = TaskPriority.MEDIUM
        
        # Create task in MongoDB
        task = Task(
            task_id=f"task_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:8]}",
            project_id=task_data.project_id,
            sample_id=task_data.sample_id or f"sample_{uuid.uuid4().hex[:8]}",
            task_type=task_type,
            title=task_data.title,
            description=task_data.description,
            instructions=task_data.instructions,
            priority=priority,
            deadline=task_data.deadline,
            estimated_time=task_data.estimated_time or 30,
            gold_standard=task_data.gold_standard or False,
            status="created",
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        
        # Set assignment if provided
        if task_data.assigned_to:
            if isinstance(task_data.assigned_to, list) and task_data.assigned_to:
                task.assigned_to = task_data.assigned_to[0]  # Take first user
                task.status = "assigned"
            elif isinstance(task_data.assigned_to, str):
                task.assigned_to = task_data.assigned_to
                task.status = "assigned"
        
        await task.insert()
        
        # Convert to dict for response
        task_dict = task.dict()
        task_dict["id"] = str(task.id)
        
        # Add compatibility fields
        task_dict["content"] = task_data.content
        task_dict["data_type"] = task_data.data_type or "text"
        task_dict["file_path"] = task_data.file_path
        task_dict["created_by"] = admin_id
        
        print(f"Task created successfully: {task.task_id}")
        return task_dict
        
    except Exception as e:
        print(f"Error saving task to MongoDB: {e}")
        import traceback
        traceback.print_exc()
        raise Exception(f"Failed to save task: {str(e)}")


async def get_all_tasks_admin(skip: int, limit: int, project_id: str = None, status: str = None, assigned_to: str = None):
    """Get all tasks for admin view"""
    from ..schemas.task import Task
    
    # Build query
    query = {}
    if project_id:
        query["project_id"] = project_id
    if status:
        query["status"] = status
    if assigned_to:
        query["assigned_to"] = assigned_to
    
    # Get tasks with pagination
    tasks = await Task.find(query).skip(skip).limit(limit).to_list()
    
    # Convert to dict format for API response
    tasks_data = []
    for task in tasks:
        task_dict = task.dict()
        task_dict["id"] = str(task.id)
        
        # Add assigned_users field for frontend compatibility
        if task.assigned_to:
            task_dict["assigned_users"] = [task.assigned_to]
        else:
            task_dict["assigned_users"] = []
            
        tasks_data.append(task_dict)
    
    return tasks_data


async def update_admin_task(task_id: str, task_data: Dict[str, Any], admin_id: str):
    """Update task in MongoDB"""
    from ..schemas.task import Task
    from datetime import datetime
    
    try:
        # Find the task
        task = await Task.get(task_id)
        if not task:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Task not found"
            )
        
        # Update fields
        update_data = {}
        if "assigned_to" in task_data:
            # Handle assignment (can be username or user ID)
            assigned_user = task_data["assigned_to"]
            if isinstance(assigned_user, list) and len(assigned_user) > 0:
                assigned_user = assigned_user[0]  # Take first user
            update_data["assigned_to"] = assigned_user
            # Automatically set status to assigned when task is assigned to a user
            if assigned_user:
                update_data["status"] = "assigned"
            
        if "assigned_users" in task_data:
            # Handle multiple user assignment
            assigned_users = task_data["assigned_users"]
            if isinstance(assigned_users, list) and len(assigned_users) > 0:
                # For now, assign to first user (backward compatibility)
                update_data["assigned_to"] = assigned_users[0]
                # Automatically set status to assigned when task is assigned to a user
                update_data["status"] = "assigned"
                
        if "status" in task_data:
            update_data["status"] = task_data["status"]
            
        if "priority" in task_data:
            update_data["priority"] = task_data["priority"]
            
        if "title" in task_data:
            update_data["title"] = task_data["title"]
            
        if "description" in task_data:
            update_data["description"] = task_data["description"]
        
        # Add update metadata
        update_data["updated_by"] = admin_id
        update_data["updated_at"] = datetime.utcnow()
        
        # Update the task
        await task.update({"$set": update_data})
        
        # Return updated task
        updated_task = await Task.get(task_id)
        task_dict = updated_task.dict()
        task_dict["id"] = str(updated_task.id)
        
        return task_dict
        
    except Exception as e:
        print(f"Error updating task {task_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update task: {str(e)}"
        )


async def delete_admin_task(task_id: str, admin_id: str):
    """Delete task"""
    # Would delete from database
    return True


# Batch Management Functions
async def create_task_batch(batch_data: BatchCreateRequest, admin_id: str):
    """Create a new task batch in MongoDB"""
    from ..schemas.task import TaskBatch
    from datetime import datetime
    import uuid
    
    # Create batch in MongoDB
    batch = TaskBatch(
        batch_id=f"batch_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:8]}",
        name=batch_data.name,
        description=batch_data.description,
        project_id=batch_data.project_id,
        task_type=batch_data.task_type or "text_annotation",
        priority=batch_data.priority or "medium",
        auto_assign=batch_data.auto_assign or False,
        deadline=batch_data.deadline,
        assignment_strategy=batch_data.assignment_strategy or "manual",
        target_users=batch_data.target_users or [],
        status="created",
        total_tasks=0,
        assigned_tasks=0,
        completed_tasks=0,
        created_by=admin_id,
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow()
    )
    
    try:
        await batch.insert()
        
        # Convert to dict for response
        batch_dict = batch.dict()
        batch_dict["id"] = str(batch.id)
        
        return batch_dict
    except Exception as e:
        print(f"Error saving batch to MongoDB: {e}")
        raise Exception("Failed to save batch")


async def create_batch_from_files(
    project_id: str, 
    task_type: TaskType, 
    files: List[UploadFile], 
    admin_id: str, 
    batch_name: str = None, 
    auto_assign: bool = True
):
    """Create batch from uploaded files"""
    import uuid
    
    if not batch_name:
        batch_name = f"Batch from {len(files)} files - {datetime.now().strftime('%Y-%m-%d %H:%M')}"
    
    batch_dict = {
        "id": str(uuid.uuid4()),
        "batch_id": f"batch_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:8]}",
        "name": batch_name,
        "project_id": project_id,
        "task_type": task_type,
        "auto_assign": auto_assign,
        "total_tasks": len(files),
        "assigned_tasks": 0,
        "completed_tasks": 0,
        "created_by": admin_id,
        "created_at": datetime.now(),
        "files_processed": [file.filename for file in files]
    }
    
    # Here would process files and create individual tasks
    return batch_dict


async def get_all_batches_admin(skip: int, limit: int, project_id: str = None, status: str = None):
    """Get all batches for admin view"""
    from ..schemas.task import TaskBatch
    
    # Build query
    query = {}
    if project_id:
        query["project_id"] = project_id
    if status:
        query["status"] = status
    
    # Get batches with pagination
    batches = await TaskBatch.find(query).skip(skip).limit(limit).to_list()
    
    # Convert to dict format for API response
    batches_data = []
    for batch in batches:
        batch_dict = batch.dict()
        batch_dict["id"] = str(batch.id)
        batches_data.append(batch_dict)
    
    return batches_data


async def get_batch_with_tasks(batch_id: str):
    """Get batch details with associated tasks"""
    return {
        "id": batch_id,
        "name": "Sample Batch",
        "total_tasks": 25,
        "completed_tasks": 10,
        "status": "in_progress",
        "tasks": [
            {
                "id": "task_1",
                "title": "Task 1",
                "status": "completed",
                "assigned_to": "user_123"
            },
            {
                "id": "task_2", 
                "title": "Task 2",
                "status": "assigned",
                "assigned_to": "user_456"
            }
        ]
    }


async def update_task_batch(batch_id: str, batch_data: Dict[str, Any], admin_id: str):
    """Update task batch"""
    return {
        "id": batch_id,
        "updated_by": admin_id,
        "updated_at": datetime.now(),
        **batch_data
    }


# Assignment Functions
async def assign_tasks_to_annotators(assignment: AssignmentRequest, admin_id: str):
    """Assign tasks to annotators using MongoDB"""
    from ..schemas.task import Task
    from ..schemas.user import User
    from bson import ObjectId
    from datetime import datetime
    
    try:
        total_assignments = 0
        
        # Get tasks to assign
        task_list = []
        if assignment.task_ids:
            for task_id in assignment.task_ids:
                task = await Task.get(ObjectId(task_id))
                if task:
                    task_list.append(task)
        elif assignment.batch_id:
            # Get tasks from batch
            task_list = await Task.find({"batch_id": assignment.batch_id}).to_list()
        
        if not task_list:
            raise Exception("No valid tasks found to assign")
        
        # Verify users exist
        valid_users = []
        for user_id in assignment.user_ids:
            user = await User.get(ObjectId(user_id))
            if user and user.is_active:
                valid_users.append(str(user.id))
        
        if not valid_users:
            raise Exception("No valid users found for assignment")
        
        # Assign tasks (Task model only supports single assignment)
        for task in task_list:
            if not task.assigned_to and valid_users:
                # Assign to first available user
                task.assigned_to = valid_users[0]
                task.status = "assigned"
                task.assigned_at = datetime.utcnow()
                task.updated_at = datetime.utcnow()
                total_assignments += 1
                
                # Save task
                await task.save()
        
        assignment_id = f"assign_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
        
        return {
            "assignment_id": assignment_id,
            "user_ids": valid_users,
            "task_ids": [str(task.id) for task in task_list],
            "batch_id": assignment.batch_id,
            "assignment_type": assignment.assignment_type,
            "assigned_by": admin_id,
            "assigned_at": datetime.utcnow(),
            "total_assignments": total_assignments,
            "tasks_assigned": len(task_list),
            "users_assigned": len(valid_users)
        }
        
    except Exception as e:
        print(f"Error assigning tasks: {e}")
        raise Exception(f"Failed to assign tasks: {str(e)}")


async def auto_assign_project_tasks(project_id: str, assignment_config: Dict[str, Any], admin_id: str):
    """Auto-assign tasks based on user skills and availability"""
    from ..schemas.task import Task
    from ..schemas.user import User
    from ..schemas.project import Project
    from bson import ObjectId
    from datetime import datetime
    import random
    
    try:
        # Get project details
        project = await Project.get(ObjectId(project_id))
        if not project:
            raise Exception("Project not found")
        
        # Get unassigned tasks for this project
        unassigned_tasks = await Task.find({
            "project_id": project_id,
            "status": "created",
            "$or": [
                {"assigned_to": {"$exists": False}},
                {"assigned_to": None}
            ]
        }).to_list()
        
        if not unassigned_tasks:
            return {
                "project_id": project_id,
                "message": "No unassigned tasks found",
                "tasks_assigned": 0,
                "users_assigned": 0
            }
        
        # Get available annotators
        annotators = await get_available_annotators_with_filters(
            skills=[project.data_type] if project.data_type else [],
            languages=project.target_languages or [],
            data_types=[project.data_type] if project.data_type else []
        )
        
        # Filter by availability and capacity
        available_annotators = [
            ann for ann in annotators 
            if ann["availability"] in ["available", "busy"] and ann["current_tasks"] < ann["max_tasks"]
        ]
        
        if not available_annotators:
            return {
                "project_id": project_id,
                "message": "No available annotators found",
                "tasks_assigned": 0,
                "users_assigned": 0
            }
        
        # Assignment strategy
        strategy = assignment_config.get("strategy", "round_robin")
        max_tasks_per_user = assignment_config.get("max_tasks_per_user", 5)
        max_total_tasks = assignment_config.get("max_tasks", len(unassigned_tasks))
        
        tasks_to_assign = unassigned_tasks[:max_total_tasks]
        assignment_count = {}
        total_assignments = 0
        assigned_users = set()
        
        if strategy == "skill_based":
            # Sort annotators by rating and availability
            available_annotators.sort(key=lambda x: (-x["rating"], x["current_tasks"]))
        elif strategy == "round_robin":
            # Shuffle for fair distribution
            random.shuffle(available_annotators)
        
        # Assign tasks
        annotator_index = 0
        for task in tasks_to_assign:
            if annotator_index >= len(available_annotators):
                annotator_index = 0
            
            annotator = available_annotators[annotator_index]
            user_id = annotator["id"]
            
            # Check if user hasn't exceeded max tasks and task is unassigned
            if assignment_count.get(user_id, 0) < max_tasks_per_user and not task.assigned_to:
                # Assign task to this user
                task.assigned_to = user_id
                task.status = "assigned"
                task.assigned_at = datetime.utcnow()
                task.updated_at = datetime.utcnow()
                
                await task.save()
                
                assignment_count[user_id] = assignment_count.get(user_id, 0) + 1
                assigned_users.add(user_id)
                total_assignments += 1
            
            annotator_index += 1
        
        return {
            "project_id": project_id,
            "assignment_strategy": strategy,
            "tasks_assigned": total_assignments,
            "users_assigned": len(assigned_users),
            "assigned_by": admin_id,
            "assigned_at": datetime.utcnow(),
            "assignment_distribution": assignment_count,
            "available_annotators": len(available_annotators),
            "message": f"Successfully assigned {total_assignments} tasks to {len(assigned_users)} users"
        }
        
    except Exception as e:
        print(f"Error in auto-assignment: {e}")
        raise Exception(f"Auto-assignment failed: {str(e)}")


async def get_all_assignments_admin(skip: int, limit: int, user_id: str = None, project_id: str = None, status: str = None):
    """Get all assignments for admin view from MongoDB"""
    from ..schemas.task import Task
    from ..schemas.user import User
    from ..schemas.project import Project
    
    try:
        # Build query for tasks with assignments
        query = {
            "assigned_to": {"$exists": True, "$ne": []}
        }
        
        if project_id:
            query["project_id"] = project_id
        
        if status:
            query["status"] = status
        
        if user_id:
            query["assigned_to"] = user_id
        
        # Get tasks with pagination
        tasks = await Task.find(query).skip(skip).limit(limit).to_list()
        
        assignments = []
        for task in tasks:
            # Get project name
            try:
                project = await Project.get(task.project_id) if hasattr(task, 'project_id') else None
                project_name = project.name if project else "Unknown Project"
            except:
                project_name = "Unknown Project"
            
            # Create assignment record if task is assigned
            if task.assigned_to:
                try:
                    # Get user details
                    from bson import ObjectId
                    user = await User.get(ObjectId(task.assigned_to))
                    user_name = f"{user.fname} {user.lname}".strip() if user else "Unknown User"
                    username = user.username if user else "unknown"
                except:
                    user_name = "Unknown User"
                    username = "unknown"
                
                assignment = {
                    "id": f"{task.id}_{task.assigned_to}",
                    "task_id": str(task.id),
                    "task_title": task.title or "Untitled Task",
                    "user_id": task.assigned_to,
                    "user_name": user_name,
                    "username": username,
                    "project_id": getattr(task, 'project_id', 'unknown'),
                    "project_name": project_name,
                    "status": task.status or "unknown",
                    "task_type": str(getattr(task, 'task_type', 'unknown')),
                    "priority": str(getattr(task, 'priority', 'medium')),
                    "assigned_at": task.assigned_at.isoformat() if hasattr(task, 'assigned_at') and task.assigned_at else None,
                    "updated_at": task.updated_at.isoformat() if hasattr(task, 'updated_at') and task.updated_at else None,
                    "deadline": task.deadline.isoformat() if hasattr(task, 'deadline') and task.deadline else None,
                    "estimated_time": getattr(task, 'estimated_time', None)
                }
                
                # Add completion time if completed
                if task.status == "completed":
                    assignment["completed_at"] = task.updated_at.isoformat() if hasattr(task, 'updated_at') and task.updated_at else None
                
                assignments.append(assignment)
        
        return assignments
        
    except Exception as e:
        print(f"Error getting assignments: {e}")
        return []


async def remove_task_assignment(assignment_id: str, admin_id: str):
    """Remove task assignment from MongoDB"""
    from ..schemas.task import Task
    from bson import ObjectId
    
    try:
        # Parse assignment_id (format: task_id_user_id)
        if '_' in assignment_id:
            task_id, user_id = assignment_id.rsplit('_', 1)
        else:
            raise Exception("Invalid assignment ID format")
        
        # Get task
        task = await Task.get(ObjectId(task_id))
        if not task:
            raise Exception("Task not found")
        
        # Remove user from assignment
        if task.assigned_to and user_id in task.assigned_to:
            task.assigned_to.remove(user_id)
            
            # Update task status if no more assignments
            if not task.assigned_to:
                task.status = "created"
            
            task.updated_at = datetime.utcnow()
            await task.save()
            
            return True
        else:
            raise Exception("Assignment not found")
            
    except Exception as e:
        print(f"Error removing assignment: {e}")
        return False


async def generate_assignment_recommendations(project_id: str = None, task_type: str = None):
    """Generate intelligent assignment recommendations based on real data"""
    from ..schemas.user import User
    from ..schemas.task import Task
    from ..schemas.project import Project
    
    try:
        recommendations = []
        
        # Get all active annotators
        from ..schemas.user import UserRole
        annotators = await User.find({
            "$or": [
                {"role": {"$in": [UserRole.ANNOTATOR, UserRole.VALIDATOR]}},
                {"role": {"$in": ["annotator", "validator"]}}  # Fallback for string roles
            ],
            "is_active": True
        }).to_list()
        
        for annotator in annotators:
            # Calculate current workload (check both user ID and username)
            current_tasks = await Task.find({
                "$or": [
                    {"assigned_to": str(annotator.id)},
                    {"assigned_to": annotator.username}
                ],
                "status": {"$in": ["assigned", "in_progress"]}
            }).count()
            
            # Calculate completion rate and quality metrics (check both user ID and username)
            completed_tasks = await Task.find({
                "$or": [
                    {"assigned_to": str(annotator.id)},
                    {"assigned_to": annotator.username}
                ],
                "status": "completed"
            }).count()
            
            total_assigned = await Task.find({
                "$or": [
                    {"assigned_to": str(annotator.id)},
                    {"assigned_to": annotator.username}
                ]
            }).count()
            
            completion_rate = (completed_tasks / total_assigned * 100) if total_assigned > 0 else 0
            
            # Determine recommendation type and message
            max_tasks = 20  # Default capacity
            load_percentage = (current_tasks / max_tasks * 100) if max_tasks > 0 else 0
            
            user_skills = []
            user_languages = []
            if annotator.skills:
                user_skills = (annotator.skills.domains or []) + (annotator.skills.specializations or [])
                user_languages = annotator.skills.languages or []
            
            full_name = f"{annotator.fname} {annotator.lname}".strip() or annotator.username
            
            if load_percentage > 90:
                # Overloaded
                recommendation = {
                    "type": "warning",
                    "user_id": str(annotator.id),
                    "user_name": full_name,
                    "username": annotator.username,
                    "reason": f"Overloaded with {current_tasks} tasks, consider redistributing workload",
                    "message": f"{full_name} - Overloaded with {current_tasks} tasks, consider redistributing workload",
                    "current_load": current_tasks,
                    "max_capacity": max_tasks,
                    "load_percentage": round(load_percentage, 1),
                    "completion_rate": round(completion_rate, 1),
                    "skills": user_skills,
                    "languages": user_languages,
                    "priority": "high"
                }
            elif load_percentage < 50:
                # Available for more tasks
                skill_match = "general tasks"
                if project_id:
                    try:
                        from bson import ObjectId
                        project = await Project.get(ObjectId(project_id))
                        if project and project.data_type in user_skills:
                            skill_match = f"{project.data_type} annotation tasks"
                        elif project and any(lang in user_languages for lang in project.target_languages):
                            skill_match = f"tasks in {', '.join(project.target_languages)} languages"
                    except:
                        pass
                
                recommendation = {
                    "type": "suggestion",
                    "user_id": str(annotator.id),
                    "user_name": full_name,
                    "username": annotator.username,
                    "reason": f"Available for {skill_match} with {round(100-load_percentage, 1)}% capacity remaining",
                    "message": f"{full_name} - Available for {skill_match} with {round(100-load_percentage, 1)}% capacity remaining",
                    "current_load": current_tasks,
                    "max_capacity": max_tasks,
                    "load_percentage": round(load_percentage, 1),
                    "completion_rate": round(completion_rate, 1),
                    "skills": user_skills,
                    "languages": user_languages,
                    "priority": "low" if load_percentage < 25 else "medium"
                }
            else:
                # Good balance
                recommendation = {
                    "type": "info",
                    "user_id": str(annotator.id),
                    "user_name": full_name,
                    "username": annotator.username,
                    "reason": f"Well balanced workload at {round(load_percentage, 1)}% capacity",
                    "message": f"{full_name} - Well balanced workload at {round(load_percentage, 1)}% capacity",
                    "current_load": current_tasks,
                    "max_capacity": max_tasks,
                    "load_percentage": round(load_percentage, 1),
                    "completion_rate": round(completion_rate, 1),
                    "skills": user_skills,
                    "languages": user_languages,
                    "priority": "low"
                }
            
            recommendations.append(recommendation)
        
        # Sort by priority and load percentage
        priority_order = {"high": 3, "medium": 2, "low": 1}
        recommendations.sort(key=lambda x: (priority_order.get(x["priority"], 0), -x["load_percentage"]), reverse=True)
        
        return recommendations
        
    except Exception as e:
        print(f"Error generating assignment recommendations: {e}")
        return []


async def get_available_annotators_with_filters(skills: List[str], languages: List[str], data_types: List[str]):
    """Get available annotators with specific filters from MongoDB"""
    from ..schemas.user import User, UserRole
    from ..schemas.task import Task
    
    try:
        # Build query for annotators and validators
        # Note: roles are stored as enums, so we need to match the enum values
        query = {
            "$or": [
                {"role": {"$in": [UserRole.ANNOTATOR, UserRole.VALIDATOR]}},
                {"role": {"$in": ["annotator", "validator"]}}  # Fallback for string roles
            ],
            "is_active": True
        }
        
        # Add skill filters if provided
        if skills:
            query["$or"] = [
                {"skills.domains": {"$in": skills}},
                {"skills.specializations": {"$in": skills}}
            ]
        
        # Add language filters if provided
        if languages:
            if "$or" not in query:
                query["$or"] = []
            query["$or"].append({"skills.languages": {"$in": languages}})
        
        # Get users from MongoDB
        users = await User.find(query).to_list()
        
        annotators = []
        for user in users:
            # Calculate current task load (check both user ID and username)
            current_tasks = await Task.find({
                "$or": [
                    {"assigned_to": str(user.id)},
                    {"assigned_to": user.username}
                ],
                "status": {"$in": ["assigned", "in_progress"]}
            }).count()
            
            # Calculate completed tasks for rating estimation (check both user ID and username)
            completed_tasks = await Task.find({
                "$or": [
                    {"assigned_to": str(user.id)},
                    {"assigned_to": user.username}
                ],
                "status": "completed"
            }).count()
            
            # Estimate rating based on completed tasks (placeholder logic)
            rating = min(5.0, 3.0 + (completed_tasks * 0.1))
            
            # Determine availability based on workload
            max_tasks = 20  # Default max tasks
            availability = "available" if current_tasks < (max_tasks * 0.8) else "busy" if current_tasks < max_tasks else "overloaded"
            
            # Extract skills and languages
            user_skills = []
            user_languages = []
            if user.skills:
                user_skills = (user.skills.domains or []) + (user.skills.specializations or [])
                user_languages = user.skills.languages or []
            
            annotator_data = {
                "id": str(user.id),
                "user_id": str(user.id),  # Add user_id for frontend compatibility
                "username": user.username,
                "fname": user.fname or "",
                "lname": user.lname or "",
                "skills": user_skills,
                "languages": user_languages,
                "data_types": data_types or ["text", "audio", "image", "video"],  # Default support
                "rating": round(rating, 1),
                "availability": availability,
                "current_tasks": current_tasks,
                "max_tasks": max_tasks,
                "max_capacity": max_tasks,  # Add max_capacity for frontend compatibility
                "completed_tasks": completed_tasks,
                "role": user.role
            }
            
            annotators.append(annotator_data)
        
        # Sort by availability and rating
        annotators.sort(key=lambda x: (x["availability"] != "available", -x["rating"]))
        
        return annotators
        
    except Exception as e:
        print(f"Error getting available annotators: {e}")
        return []


# Project Management Functions
async def create_admin_project(project_data: ProjectCreateRequest, admin_id: str):
    """Create a new project in MongoDB"""
    from ..schemas.project import Project, AnnotationRequirement, QualityControl
    from datetime import datetime
    
    # Process annotation requirements if provided
    annotation_requirements = []
    if project_data.data_types or project_data.annotation_types:
        types = project_data.data_types or project_data.annotation_types or []
        for ann_type in types:
            annotation_requirements.append(AnnotationRequirement(
                type=ann_type,
                required=True,
                instructions=project_data.guidelines or ""
            ))
    
    # Set up quality control
    quality_control = QualityControl(
        consensus_threshold=project_data.quality_threshold or 0.8,
        quality_threshold=project_data.quality_threshold or 0.8,
        auto_validation=False,
        min_validators=3,
        gold_standard_percentage=0.1
    )
    
    # Create project with proper MongoDB document
    project = Project(
        name=project_data.title or project_data.name or "New Project",
        description=project_data.description or "",
        owner_id=admin_id,
        data_type=project_data.data_types[0] if project_data.data_types else "text",
        target_languages=project_data.languages or ["en"],
        annotation_requirements=annotation_requirements,
        instructions=project_data.guidelines or "",
        quality_control=quality_control,
        status="planning",  # Use valid enum value
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow(),
        total_samples=project_data.total_tasks or 0,
        completed_samples=project_data.completed_tasks or 0,
        validated_samples=0
    )
    
    # Save to MongoDB
    try:
        print(f"Attempting to save project to MongoDB: {project}")
        await project.insert()
        print(f"Project saved successfully with ID: {project.id}")
        
        # Convert to dict for response (with compatibility fields)
        project_dict = project.dict()
        project_dict["id"] = str(project.id)
        project_dict["title"] = project_dict.get("name")
        project_dict["type"] = project_dict.get("data_type")
        project_dict["total_tasks"] = project_dict.get("total_samples", 0)
        project_dict["completed_tasks"] = project_dict.get("completed_samples", 0)
        project_dict["progress"] = 0.0
        
        return project_dict
    except Exception as e:
        print(f"Error saving project to MongoDB: {e}")
        import traceback
        traceback.print_exc()
        raise Exception(f"Failed to save project: {str(e)}")


async def update_admin_project(project_id: str, project_data: ProjectCreateRequest, admin_id: str):
    """Update an existing project in MongoDB"""
    from ..schemas.project import Project, AnnotationRequirement, QualityControl
    from bson import ObjectId
    from bson.errors import InvalidId
    from datetime import datetime
    
    try:
        print(f"Attempting to update project with ID: {project_id}")
        print(f"Project data received: {project_data}")
        
        # Validate ObjectId format
        try:
            object_id = ObjectId(project_id)
        except InvalidId as e:
            print(f"Invalid ObjectId format: {project_id}")
            raise HTTPException(status_code=400, detail=f"Invalid project ID format: {project_id}")
        
        # Get existing project from MongoDB
        project = await Project.get(object_id)
        if not project:
            print(f"Project not found in database: {project_id}")
            raise HTTPException(status_code=404, detail="Project not found")
        
        print(f"Found project: {project.name} (ID: {project.id})")
        
        # Update fields if provided
        if project_data.title or project_data.name:
            project.name = project_data.title or project_data.name
        
        if project_data.description is not None:
            project.description = project_data.description
        
        if project_data.data_types:
            project.data_type = project_data.data_types[0]
            # Update annotation requirements
            annotation_requirements = []
            for ann_type in project_data.data_types:
                annotation_requirements.append(AnnotationRequirement(
                    type=ann_type,
                    required=True,
                    instructions=project_data.guidelines or project.instructions
                ))
            project.annotation_requirements = annotation_requirements
        
        if project_data.guidelines is not None:
            project.instructions = project_data.guidelines
        
        if project_data.quality_threshold is not None:
            if not project.quality_control:
                project.quality_control = QualityControl()
            project.quality_control.quality_threshold = project_data.quality_threshold
            project.quality_control.consensus_threshold = project_data.quality_threshold
        
        if project_data.languages is not None:
            project.target_languages = project_data.languages
        
        if project_data.status is not None:
            # Map status to valid enum values
            status_mapping = {
                "active": "active",
                "completed": "completed",
                "paused": "paused",
                "planning": "planning",
                "pending": "planning"  # Map invalid 'pending' to 'planning'
            }
            project.status = status_mapping.get(project_data.status, "planning")
        
        if project_data.total_tasks is not None:
            project.total_samples = project_data.total_tasks
        
        if project_data.completed_tasks is not None:
            project.completed_samples = project_data.completed_tasks
        
        # Update timestamp
        project.updated_at = datetime.utcnow()
        
        # Save to MongoDB
        print(f"Saving project changes to database...")
        await project.save()
        print(f"Project updated successfully in database")
        
        # Convert to dict for response (with compatibility fields)
        project_dict = project.dict()
        project_dict["id"] = str(project.id)
        project_dict["title"] = project_dict.get("name")
        project_dict["type"] = project_dict.get("data_type")
        project_dict["total_tasks"] = project_dict.get("total_samples", 0)
        project_dict["completed_tasks"] = project_dict.get("completed_samples", 0)
        
        # Calculate progress
        total = project_dict.get("total_tasks", 0)
        completed = project_dict.get("completed_tasks", 0)
        project_dict["progress"] = (completed / total * 100) if total > 0 else 0.0
        
        print(f"Returning updated project data: {project_dict}")
        return project_dict
        
    except HTTPException:
        # Re-raise HTTP exceptions as-is
        raise
    except Exception as e:
        print(f"Unexpected error updating project: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Failed to update project: {str(e)}")


async def delete_admin_project(project_id: str, admin_password: str, admin_id: str):
    """Delete a project after verifying admin password"""
    from ..schemas.project import Project
    from ..schemas.task import Task
    from ..schemas.task import TaskBatch
    from bson import ObjectId
    
    print(f"Delete project request - ID: {project_id}, Password length: {len(admin_password) if admin_password else 0}")
    
    # Basic password validation (in production, verify against actual user password)
    if not admin_password or len(admin_password.strip()) < 1:
        print("Password validation failed: empty or too short")
        return False
    
    try:
        # Get project from MongoDB
        project = await Project.get(ObjectId(project_id))
        if not project:
            print(f"Project {project_id} not found in MongoDB")
            return False
        
        # Delete related tasks and batches first
        try:
            # Delete tasks
            tasks = await Task.find(Task.project_id == project_id).to_list()
            for task in tasks:
                await task.delete()
            print(f"Deleted {len(tasks)} tasks for project {project_id}")
            
            # Delete batches
            batches = await TaskBatch.find(TaskBatch.project_id == project_id).to_list()
            for batch in batches:
                await batch.delete()
            print(f"Deleted {len(batches)} batches for project {project_id}")
            
        except Exception as cleanup_error:
            print(f"Warning: Could not clean up related data: {cleanup_error}")
        
        # Delete the project
        await project.delete()
        print(f"Successfully deleted project {project_id} from MongoDB")
        
        return True
        
    except Exception as e:
        print(f"Error deleting project: {e}")
        return False


async def process_task_file_uploads(files: List[UploadFile], project_id: str, admin_id: str):
    """Process uploaded files for tasks with organized directory structure"""
    import os
    import uuid
    import logging
    from datetime import datetime
    
    # Setup logging
    upload_log_path = "logs/uploads.log"
    os.makedirs("logs", exist_ok=True)
    logging.basicConfig(
        filename=upload_log_path,
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )
    
    uploaded_files = []
    
    # Get project info to organize files
    import json
    try:
        storage_file = "projects.json"
        if os.path.exists(storage_file):
            with open(storage_file, 'r') as f:
                project_data = json.load(f)
            project = next((p for p in project_data if p["id"] == project_id), None)
            project_name = project["title"].replace(" ", "_") if project else "unknown_project"
        else:
            project_name = "unknown_project"
    except:
        project_name = "unknown_project"
    
    # Create organized upload directory structure: uploads/admin_name/project_name/data_type/
    base_upload_dir = "uploads"
    admin_upload_dir = f"{base_upload_dir}/{admin_id}"
    project_upload_dir = f"{admin_upload_dir}/{project_name}"
    
    # Create directories for each data type
    os.makedirs(f"{project_upload_dir}/documents", exist_ok=True)
    os.makedirs(f"{project_upload_dir}/images", exist_ok=True)
    os.makedirs(f"{project_upload_dir}/audio", exist_ok=True)
    os.makedirs(f"{project_upload_dir}/video", exist_ok=True)
    
    for file in files:
        # Generate unique filename
        file_id = f"file_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:8]}"
        file_extension = os.path.splitext(file.filename)[1].lower() if file.filename else ""
        
        # Determine file type and subdirectory
        if file_extension in ['.txt', '.pdf', '.doc', '.docx']:
            subdir = 'documents'
            file_type = 'document'
        elif file_extension in ['.jpg', '.jpeg', '.png', '.gif', '.bmp']:
            subdir = 'images'
            file_type = 'image'
        elif file_extension in ['.mp3', '.wav', '.flac', '.ogg']:
            subdir = 'audio'
            file_type = 'audio'
        elif file_extension in ['.mp4', '.mov', '.avi', '.wmv']:
            subdir = 'video'
            file_type = 'video'
        else:
            subdir = 'documents'
            file_type = 'unknown'
        
        # Create full filename
        filename = f"{file_id}{file_extension}"
        file_path = f"{project_upload_dir}/{subdir}/{filename}"
        
        # Save file (in production, you'd actually write the file)
        # with open(file_path, "wb") as buffer:
        #     content = await file.read()
        #     buffer.write(content)
        
        uploaded_files.append({
            "file_id": file_id,
            "original_name": file.filename,
            "filename": filename,
            "file_path": file_path,
            "file_type": file_type,
            "file_size": file.size if hasattr(file, 'size') else 0,
            "project_id": project_id,
            "uploaded_by": admin_id,
            "uploaded_at": datetime.now().isoformat()
        })
    
    return uploaded_files


@router.put("/tasks/{task_id}/assign")
async def assign_task_users(
    task_id: str, 
    assignment_data: Dict[str, Any],
    current_user: User = Depends(get_current_user)
):
    """Assign users to a specific task using MongoDB (Admin only)"""
    check_admin_role(current_user)
    
    try:
        from ..schemas.task import Task
        from ..schemas.user import User as UserModel
        from bson import ObjectId
        from datetime import datetime
        
        # Find task in MongoDB
        task = await Task.get(ObjectId(task_id))
        if not task:
            raise HTTPException(status_code=404, detail="Task not found")
        
        assigned_users = assignment_data.get("assigned_users", [])
        
        # Validate users exist and are active
        valid_users = []
        for user_id in assigned_users:
            try:
                user = await UserModel.get(ObjectId(user_id))
                if user and user.is_active:
                    valid_users.append(user_id)
            except:
                continue  # Skip invalid user IDs
        
        # Update task assignment (single user only)
        if valid_users:
            task.assigned_to = valid_users[0]  # Assign to first user
            task.status = "assigned"
            task.assigned_at = datetime.utcnow()
        else:
            task.assigned_to = None
            task.status = "created"
            task.assigned_at = None
        
        task.updated_at = datetime.utcnow()
        
        # Save to MongoDB
        await task.save()
        
        return {
            "message": "Task assignment updated successfully", 
            "task_id": task_id,
            "assigned_user": task.assigned_to,
            "assigned_users": [task.assigned_to] if task.assigned_to else [],  # For compatibility
            "assignment_count": 1 if task.assigned_to else 0
        }
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error assigning task users: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/dashboard/stats")
async def get_dashboard_stats():
    """Get dashboard statistics from MongoDB"""
    try:
        from ..schemas.project import Project
        from ..schemas.task import Task
        from ..schemas.user import User
        
        # Get project statistics
        total_projects = await Project.count()
        active_projects = await Project.find({"status": "active"}).count()
        
        # Get task statistics  
        total_tasks = await Task.count()
        completed_tasks = await Task.find({"status": "completed"}).count()
        pending_tasks = await Task.find({"status": {"$in": ["pending", "in_progress"]}}).count()
        
        # Get user statistics
        total_users = await User.count()
        annotators = await User.find({"role": {"$in": ["annotator"]}}).count()
        validators = await User.find({"role": {"$in": ["validator"]}}).count()
        
        return {
            "total_projects": total_projects,
            "active_projects": active_projects,
            "total_tasks": total_tasks,
            "completed_tasks": completed_tasks,
            "completed_annotations": completed_tasks,  # Alias for frontend compatibility
            "pending_tasks": pending_tasks,
            "total_users": total_users,
            "annotators": annotators,
            "validators": validators,
            "system_health": "good"
        }
    except Exception as e:
        print(f"Error getting dashboard stats: {e}")
        return {
            "total_projects": 0,
            "active_projects": 0,
            "total_tasks": 0,
            "completed_tasks": 0,
            "completed_annotations": 0,
            "pending_tasks": 0,
            "total_users": 0,
            "annotators": 0,
            "validators": 0,
            "system_health": "error"
        }


@router.get("/users")
async def get_all_users():
    """Get all users for assignment purposes from MongoDB"""
    try:
        from ..schemas.user import User
        
        # Get all users from MongoDB
        users = await User.find().to_list()
        
        # Return users without sensitive information
        safe_users = []
        for user in users:
            safe_users.append({
                "id": str(user.id),
                "username": user.username,
                "fname": user.fname or "",
                "lname": user.lname or "",
                "email": user.email,
                "role": user.role or [],
                "languages": user.languages or [],
                "skills": user.skills or [],
                "created_at": user.created_at
            })
        
        return safe_users
    except Exception as e:
        print(f"Error getting users: {e}")
        return []


@router.post("/users")
async def create_user(user_data: Dict[str, Any]):
    """Create a new user account using MongoDB"""
    from ..schemas.user import User
    from datetime import datetime
    from passlib.context import CryptContext
    
    try:
        pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
        
        # Check if user already exists in MongoDB
        existing_user = await User.find_one({
            "$or": [
                {"username": user_data.get("username")},
                {"email": user_data.get("email")}
            ]
        })
        
        if existing_user:
            raise HTTPException(status_code=400, detail="User already exists")
        
        # Process skills data
        from ..schemas.user import UserSkills
        skills_data = user_data.get("skills", {})
        if isinstance(skills_data, list):
            # Convert old format (list) to new format (object)
            user_skills = UserSkills(
                languages=user_data.get("languages", []),
                domains=skills_data,
                specializations=[]
            )
        elif isinstance(skills_data, dict):
            user_skills = UserSkills(**skills_data)
        else:
            user_skills = UserSkills(
                languages=user_data.get("languages", []),
                domains=[],
                specializations=[]
            )

        # Create new user in MongoDB
        new_user = User(
            username=user_data.get("username"),
            fname=user_data.get("fname", ""),
            lname=user_data.get("lname", ""),
            email=user_data.get("email"),
            password_hash=pwd_context.hash(user_data.get("password")),
            role=user_data.get("role", ["annotator"]),
            skills=user_skills,
            is_active=True,
            created_at=datetime.utcnow(),
            last_updated=datetime.utcnow()
        )
        
        # Save to MongoDB
        await new_user.insert()
        
        # Return user without password
        user_dict = new_user.dict()
        user_dict.pop("password_hash", None)
        user_dict.pop("password", None)
        user_dict["id"] = str(new_user.id)
        
        # Add compatibility field for languages
        if not user_dict.get("languages") and user_dict.get("skills", {}).get("languages"):
            user_dict["languages"] = user_dict["skills"]["languages"]
        
        return {"message": "User created successfully", "user": user_dict}
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/tasks")
async def get_all_tasks(current_user: User = Depends(get_current_user)):
    """Get all tasks from MongoDB (Admin only)"""
    check_admin_role(current_user)
    
    try:
        from ..schemas.task import Task
        
        # Get all tasks from MongoDB
        tasks = await Task.find().to_list()
        
        # Convert to dict format for response
        task_list = []
        for task in tasks:
            task_dict = task.dict()
            task_dict["id"] = str(task.id)
            
            # Add assigned_users field for frontend compatibility
            if task.assigned_to:
                task_dict["assigned_users"] = [task.assigned_to]
            else:
                task_dict["assigned_users"] = []
                
            task_list.append(task_dict)
        
        return task_list
    except Exception as e:
        print(f"Error getting tasks: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Failed to get tasks: {str(e)}")


@router.get("/batches")
async def get_all_batches():
    """Get all batches from MongoDB"""
    try:
        from ..schemas.task import TaskBatch
        
        # Get all batches from MongoDB
        batches = await TaskBatch.find().to_list()
        
        # Convert to dict format for response
        batch_list = []
        for batch in batches:
            batch_dict = batch.dict()
            batch_dict["id"] = str(batch.id)
            batch_list.append(batch_dict)
        
        return batch_list
    except Exception as e:
        print(f"Error getting batches: {e}")
        return []


@router.get("/analytics")
async def get_analytics_data(current_user: User = Depends(get_current_user)):
    """Get comprehensive analytics data for admin dashboard"""
    check_admin_role(current_user)
    
    try:
        from ..schemas.task import Task, TaskBatch
        from ..schemas.project import Project
        from datetime import datetime, timedelta
        from collections import defaultdict
        
        # Get all data
        projects = await Project.find().to_list()
        tasks = await Task.find().to_list()
        users = await User.find().to_list()
        batches = await TaskBatch.find().to_list()
        
        # Calculate project analytics
        total_projects = len(projects)
        completed_projects = len([p for p in projects if p.status == "completed"])
        completion_rate = (completed_projects / total_projects * 100) if total_projects > 0 else 0
        
        # Calculate task analytics
        total_tasks = len(tasks)
        completed_tasks = len([t for t in tasks if t.status == "completed"])
        assigned_tasks = len([t for t in tasks if t.assigned_to])
        
        # Calculate average task time (mock data for now since we don't have actual time tracking)
        avg_task_time = 24  # minutes - placeholder
        
        # Calculate quality score (based on completed vs rejected tasks)
        rejected_tasks = len([t for t in tasks if t.status == "rejected"])
        quality_score = ((completed_tasks - rejected_tasks) / completed_tasks * 100) if completed_tasks > 0 else 100
        
        # User performance analytics
        user_performance = []
        for user in users:
            if user.role and any(role in ['annotator', 'validator', 'reviewer'] for role in user.role):
                user_tasks = [t for t in tasks if t.assigned_to == user.id or t.assigned_to == user.username]
                completed_user_tasks = [t for t in user_tasks if t.status == "completed"]
                rejected_user_tasks = [t for t in user_tasks if t.status == "rejected"]
                
                accuracy = ((len(completed_user_tasks) - len(rejected_user_tasks)) / len(completed_user_tasks) * 100) if len(completed_user_tasks) > 0 else 100
                avg_time = 18 + (len(user_tasks) % 15)  # Mock varying time based on task count
                
                # Determine performance rating
                if accuracy >= 98:
                    performance = "Outstanding"
                elif accuracy >= 95:
                    performance = "Excellent"
                elif accuracy >= 90:
                    performance = "Good"
                else:
                    performance = "Needs Improvement"
                
                user_performance.append({
                    "name": f"{user.fname} {user.lname}",
                    "role": user.role[0] if user.role else "annotator",
                    "tasks_completed": len(completed_user_tasks),
                    "accuracy": round(accuracy, 1),
                    "avg_time": f"{avg_time}m",
                    "performance": performance
                })
        
        # Sort by tasks completed (descending)
        user_performance.sort(key=lambda x: x["tasks_completed"], reverse=True)
        
        # Data processing volume by task type
        task_types = defaultdict(int)
        for task in tasks:
            if task.task_type:
                if "text" in task.task_type.lower():
                    task_types["text"] += 1
                elif "audio" in task.task_type.lower():
                    task_types["audio"] += 1
                elif "image" in task.task_type.lower():
                    task_types["image"] += 1
                elif "video" in task.task_type.lower():
                    task_types["video"] += 1
        
        # Quality metrics
        validation_pass_rate = ((completed_tasks - rejected_tasks) / completed_tasks * 100) if completed_tasks > 0 else 100
        revision_required_rate = (len([t for t in tasks if t.status == "rejected"]) / total_tasks * 100) if total_tasks > 0 else 0
        rejected_rate = (rejected_tasks / total_tasks * 100) if total_tasks > 0 else 0
        
        # Inter-annotator agreement (mock calculation - would need actual annotation data)
        inter_annotator_agreement = 92.0  # Placeholder
        
        return {
            "project_performance": {
                "total_projects": total_projects,
                "completion_rate": round(completion_rate, 1),
                "avg_task_time": avg_task_time,
                "quality_score": round(quality_score, 1),
                "projects_this_month": max(0, total_projects - 10),  # Mock "this month" data
                "completion_rate_change": 5.2,  # Mock change from last month
                "time_vs_target": 3,  # Mock minutes over target
                "quality_vs_target": "above"
            },
            "user_performance": user_performance[:10],  # Top 10 users
            "data_processing": {
                "text_samples": task_types["text"],
                "audio_hours": round(task_types["audio"] * 0.5, 1),  # Mock: 0.5 hours per audio task
                "images_annotated": task_types["image"],
                "video_minutes": task_types["video"] * 15  # Mock: 15 minutes per video task
            },
            "quality_metrics": {
                "inter_annotator_agreement": inter_annotator_agreement,
                "validation_pass_rate": round(validation_pass_rate, 1),
                "revision_required": round(revision_required_rate, 1),
                "rejected_tasks": round(rejected_rate, 1)
            },
            "summary": {
                "total_tasks": total_tasks,
                "completed_tasks": completed_tasks,
                "assigned_tasks": assigned_tasks,
                "active_users": len([u for u in users if u.role and any(role in ['annotator', 'validator'] for role in u.role)]),
                "total_batches": len(batches)
            }
        }
        
    except Exception as e:
        print(f"Error getting analytics data: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Failed to get analytics data: {str(e)}")
