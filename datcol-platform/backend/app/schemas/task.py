from beanie import Document, Indexed
from pydantic import BaseModel, Field, field_validator
from typing import List, Optional, Dict, Any, Union
from datetime import datetime
from enum import Enum


class TaskType(str, Enum):
    # Legacy types (for backward compatibility)
    TEXT_ANNOTATION = "text_annotation"
    IMAGE_ANNOTATION = "image_annotation"
    AUDIO_ANNOTATION = "audio_annotation"
    VIDEO_ANNOTATION = "video_annotation"
    VALIDATION = "validation"
    QUALITY_CHECK = "quality_check"
    
    # Text tasks
    TEXT_TRANSLATION = "text_translation"
    TEXT_TRANSLITERATION = "text_transliteration"
    TEXT_TRANSCRIPTION = "text_transcription"
    TEXT_SENTIMENT_ANALYSIS = "text_sentiment_analysis"
    TEXT_ENTITY_EXTRACTION = "text_entity_extraction"
    TEXT_CLASSIFICATION = "text_classification"
    TEXT_GRAMMAR_CORRECTION = "text_grammar_correction"
    TEXT_SUMMARIZATION = "text_summarization"
    TEXT_KEYWORD_EXTRACTION = "text_keyword_extraction"
    TEXT_LANGUAGE_DETECTION = "text_language_detection"
    
    # Audio tasks
    AUDIO_SPEECH_TRANSCRIPTION = "audio_speech_transcription"
    AUDIO_SPEAKER_IDENTIFICATION = "audio_speaker_identification"
    AUDIO_LANGUAGE_DETECTION = "audio_language_detection"
    AUDIO_TRANSLATION = "audio_translation"
    AUDIO_EMOTION_RECOGNITION = "audio_emotion_recognition"
    AUDIO_QUALITY_RATING = "audio_quality_rating"
    AUDIO_NOISE_ASSESSMENT = "audio_noise_assessment"
    AUDIO_MUSIC_TRANSCRIPTION = "audio_music_transcription"
    AUDIO_SOUND_CLASSIFICATION = "audio_sound_classification"
    
    # Image tasks
    IMAGE_OBJECT_DETECTION = "image_object_detection"
    IMAGE_CLASSIFICATION = "image_classification"
    IMAGE_CAPTIONING = "image_captioning"
    IMAGE_OCR_EXTRACTION = "image_ocr_extraction"
    IMAGE_FACIAL_RECOGNITION = "image_facial_recognition"
    IMAGE_SCENE_DESCRIPTION = "image_scene_description"
    IMAGE_COLOR_ANALYSIS = "image_color_analysis"
    IMAGE_QUALITY_ASSESSMENT = "image_quality_assessment"
    IMAGE_CONTENT_MODERATION = "image_content_moderation"
    
    # Video tasks
    VIDEO_TRANSCRIPTION = "video_transcription"
    VIDEO_ACTION_RECOGNITION = "video_action_recognition"
    VIDEO_OBJECT_TRACKING = "video_object_tracking"
    VIDEO_SCENE_SEGMENTATION = "video_scene_segmentation"
    VIDEO_SUBTITLE_CREATION = "video_subtitle_creation"
    VIDEO_CLASSIFICATION = "video_classification"
    VIDEO_FACE_DETECTION = "video_face_detection"
    VIDEO_MOTION_ANALYSIS = "video_motion_analysis"
    VIDEO_SUMMARIZATION = "video_summarization"


class TaskStatus(str, Enum):
    CREATED = "created"
    ASSIGNED = "assigned"
    IN_PROGRESS = "in_progress"
    SUBMITTED = "submitted"
    VALIDATED = "validated"
    REJECTED = "rejected"
    COMPLETED = "completed"
    EXPIRED = "expired"


class TaskPriority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"


class TaskConfig(BaseModel):
    time_limit: Optional[int] = None  # minutes
    max_attempts: int = 3
    requires_validation: bool = True
    auto_save_interval: int = 300  # seconds
    show_confidence_slider: bool = True
    allow_partial_submission: bool = False
    custom_fields: Dict[str, Any] = {}


class TaskReward(BaseModel):
    base_amount: float = 0.0
    currency: str = "USD"
    bonus_criteria: Dict[str, Any] = {}
    quality_multiplier: float = 1.0


class Task(Document):
    task_id: Indexed(str, unique=True) # type: ignore
    project_id: str
    sample_id: str
    
    # Task definition
    task_type: TaskType
    title: str
    description: Optional[str] = None
    instructions: Optional[str] = None
    
    # Assignment
    assigned_to: Optional[str] = None  # user ID
    assigned_at: Optional[datetime] = None
    assignment_batch: Optional[str] = None
    
    @field_validator('assigned_to', mode='before')
    @classmethod
    def convert_assigned_to(cls, v):
        """Convert assigned_to from list to string for backward compatibility"""
        if isinstance(v, list):
            # If it's a list, take the first element
            return v[0] if v else None
        return v
    
    # Configuration
    config: TaskConfig = TaskConfig()
    priority: TaskPriority = TaskPriority.MEDIUM
    
    # Rewards and incentives
    reward: TaskReward = TaskReward()
    
    # Status tracking
    status: TaskStatus = TaskStatus.CREATED
    progress_percentage: float = 0.0
    
    # Time tracking
    estimated_time: Optional[int] = None  # minutes
    actual_time_spent: Optional[int] = None
    started_at: Optional[datetime] = None
    submitted_at: Optional[datetime] = None
    deadline: Optional[datetime] = None
    
    # Attempt tracking
    attempt_count: int = 0
    max_attempts: int = 3
    
    # Timestamps
    created_at: datetime = Field(default_factory=lambda: datetime.utcnow())
    updated_at: datetime = Field(default_factory=lambda: datetime.utcnow())
    
    # Quality control
    requires_consensus: bool = False
    gold_standard: bool = False
    expected_answer: Optional[Dict[str, Any]] = None
    
    class Settings:
        collection = "tasks"


class TaskAssignment(Document):
    task_id: str
    user_id: str
    project_id: str
    
    # Assignment details
    assigned_at: datetime = Field(default_factory=lambda: datetime.utcnow())
    assigned_by: Optional[str] = None  # admin user ID
    batch_id: Optional[str] = None
    assignment_type: str = "freelance"  # "freelance" or "bound"
    
    # Status
    status: TaskStatus = TaskStatus.ASSIGNED
    accepted_at: Optional[datetime] = None
    started_at: Optional[datetime] = None
    last_activity: Optional[datetime] = None
    deadline: Optional[datetime] = None
    
    # Completion
    submitted_at: Optional[datetime] = None
    submission_data: Optional[Dict[str, Any]] = None
    completion_time: Optional[int] = None  # minutes
    
    # Quality metrics
    quality_score: Optional[float] = None
    confidence_score: Optional[float] = None
    validation_status: Optional[str] = None
    validator_feedback: Optional[str] = None
    
    # Attempts
    attempt_number: int = 1
    previous_attempts: List[Dict[str, Any]] = []
    
    # Notes and feedback
    user_notes: Optional[str] = None
    admin_notes: Optional[str] = None
    
    class Settings:
        collection = "task_assignments"


class TaskBatch(Document):
    batch_id: Indexed(str, unique=True) # type: ignore
    project_id: str
    
    # Batch details
    name: str
    description: Optional[str] = None
    task_ids: List[str] = []
    
    # Assignment strategy
    assignment_strategy: str = "round_robin"  # round_robin, skill_based, random
    target_users: List[str] = []  # user IDs
    
    # Status
    status: str = "created"
    total_tasks: int = 0
    assigned_tasks: int = 0
    completed_tasks: int = 0
    
    # Configuration
    auto_assign: bool = True
    deadline: Optional[datetime] = None
    priority: TaskPriority = TaskPriority.MEDIUM
    
    # Timestamps
    created_at: datetime = Field(default_factory=lambda: datetime.utcnow())
    updated_at: datetime = Field(default_factory=lambda: datetime.utcnow())
    
    class Settings:
        collection = "task_batches"


class WorkSession(Document):
    user_id: str
    task_id: Optional[str] = None
    project_id: Optional[str] = None
    
    # Session details
    session_id: str
    started_at: datetime = Field(default_factory=lambda: datetime.utcnow())
    ended_at: Optional[datetime] = None
    duration_minutes: Optional[int] = None
    
    # Activity tracking
    tasks_completed: int = 0
    tasks_started: int = 0
    keystrokes: int = 0
    mouse_clicks: int = 0
    idle_time_minutes: int = 0
    
    # Quality metrics
    average_confidence: Optional[float] = None
    errors_made: int = 0
    corrections_made: int = 0
    
    # Device and context
    device_info: Dict[str, Any] = {}
    browser_info: Dict[str, Any] = {}
    screen_resolution: Optional[str] = None
    
    class Settings:
        collection = "work_sessions"
