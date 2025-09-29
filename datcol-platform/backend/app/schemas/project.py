from beanie import Document, Indexed
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum
from bson import ObjectId


class ProjectStatus(str, Enum):
    PLANNING = "planning"
    ACTIVE = "active"
    PAUSED = "paused"
    COMPLETED = "completed"
    ARCHIVED = "archived"


class ProjectVisibility(str, Enum):
    PUBLIC = "public"
    PRIVATE = "private"
    ORGANIZATION = "organization"


class DataSourceType(str, Enum):
    UPLOAD = "upload"
    STREAMING = "streaming"
    API = "api"
    CRAWL = "crawl"


class AnnotationRequirement(BaseModel):
    type: str  # The annotation type (translation, sentiment_analysis, etc.)
    label_set: List[str] = []
    required: bool = True
    instructions: Optional[str] = None
    examples: List[Dict[str, Any]] = []
    
    # Configuration specific to annotation type
    source_language: Optional[str] = None
    target_language: Optional[str] = None
    source_script: Optional[str] = None
    target_script: Optional[str] = None
    validation_criteria: Optional[str] = None
    quality_weight: Optional[float] = None
    
    # Additional configuration options
    custom_config: Dict[str, Any] = {}


class QualityControl(BaseModel):
    consensus_threshold: float = 0.8
    min_validators: int = 3
    auto_validation: bool = False
    quality_threshold: float = 0.85
    gold_standard_percentage: float = 0.1


class Project(Document):
    name: str
    description: Optional[str] = None
    owner_id: str
    organization_id: Optional[str] = None
    
    # Project configuration
    data_type: str  # text, audio, image, video, multimodal
    source_language: Optional[str] = None
    target_languages: List[str] = []
    
    # Requirements
    annotation_requirements: List[AnnotationRequirement] = []
    instructions: Optional[str] = None
    guidelines_url: Optional[str] = None
    examples: List[Dict[str, Any]] = []
    
    # Data source
    data_source_type: DataSourceType = DataSourceType.UPLOAD
    data_source_config: Dict[str, Any] = {}
    
    # Quality control
    quality_control: QualityControl = QualityControl()
    
    # Status and visibility
    status: ProjectStatus = ProjectStatus.PLANNING
    visibility: ProjectVisibility = ProjectVisibility.PRIVATE
    
    # Resources and limits
    max_annotators: Optional[int] = None
    budget_limit: Optional[float] = None
    deadline: Optional[datetime] = None
    priority_level: int = 1  # 1-5 scale
    
    # Team
    team_members: List[str] = []  # user IDs
    collaborators: List[Dict[str, Any]] = []
    
    # Statistics
    total_samples: int = 0
    completed_samples: int = 0
    validated_samples: int = 0
    
    # Timestamps
    created_at: datetime = Field(default_factory=lambda: datetime.utcnow())
    updated_at: datetime = Field(default_factory=lambda: datetime.utcnow())
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    
    # Tags and categories
    tags: List[str] = []
    category: Optional[str] = None
    
    class Settings:
        collection = "projects"


class DataSample(Document):
    project_id: str
    sample_id: str
    
    # Content
    data_type: str
    content: Optional[Dict[str, Any]] = None
    file_path: Optional[str] = None
    file_url: Optional[str] = None
    file_size: Optional[int] = None
    
    # Metadata
    metadata: Dict[str, Any] = {}
    source: Optional[str] = None
    original_filename: Optional[str] = None
    
    # Processing status
    is_processed: bool = False
    processing_status: str = "pending"
    processing_errors: List[str] = []
    
    # Assignment
    assigned_to: List[str] = []  # user IDs
    assignment_history: List[Dict[str, Any]] = []
    
    # Quality
    gold_standard: bool = False
    difficulty_level: Optional[int] = None
    expected_time: Optional[int] = None  # in minutes
    
    # Status
    annotation_count: int = 0
    validation_count: int = 0
    consensus_reached: bool = False
    final_annotation: Optional[Dict[str, Any]] = None
    
    # Timestamps
    created_at: datetime = Field(default_factory=lambda: datetime.utcnow())
    last_updated: datetime = Field(default_factory=lambda: datetime.utcnow())
    
    class Settings:
        collection = "data_samples"


class ProjectStats(Document):
    project_id: Indexed(str, unique=True) # type: ignore
    
    # Progress metrics
    total_samples: int = 0
    annotated_samples: int = 0
    validated_samples: int = 0
    rejected_samples: int = 0
    completion_rate: float = 0.0
    
    # Quality metrics
    average_quality_score: float = 0.0
    consensus_rate: float = 0.0
    inter_annotator_agreement: float = 0.0
    validation_acceptance_rate: float = 0.0
    
    # Performance metrics
    average_annotation_time: float = 0.0
    throughput_per_day: float = 0.0
    active_annotators: int = 0
    
    # Cost tracking
    total_cost: float = 0.0
    cost_per_annotation: float = 0.0
    budget_utilization: float = 0.0
    
    # Time tracking
    estimated_completion_date: Optional[datetime] = None
    days_since_start: int = 0
    days_to_completion: Optional[int] = None
    
    # Data breakdown
    data_type_breakdown: Dict[str, int] = {}
    annotation_type_breakdown: Dict[str, int] = {}
    quality_distribution: Dict[str, int] = {}
    
    last_updated: datetime = Field(default_factory=lambda: datetime.utcnow())
    
    class Settings:
        collection = "project_stats"
