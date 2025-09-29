from beanie import Document, Indexed
from pydantic import BaseModel, EmailStr, Field
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from enum import Enum


class UserRole(str, Enum):
    ADMIN = "admin"
    ANNOTATOR = "annotator"
    VALIDATOR = "validator"


class QualificationLevel(str, Enum):
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    EXPERT = "expert"


class UserSkills(BaseModel):
    languages: List[str] = []
    domains: List[str] = []
    specializations: List[str] = []


class AvailabilityHours(BaseModel):
    start_time: str = "09:00"
    end_time: str = "17:00"
    working_days: List[str] = ["monday", "tuesday", "wednesday", "thursday", "friday"]


class User(Document):
    fname: str
    lname: str
    username: Indexed(str, unique=True) # type: ignore
    email: Indexed(EmailStr, unique=True) # type: ignore
    password_hash: str
    role: List[UserRole] = [UserRole.ANNOTATOR]
    bio: Optional[str] = None
    profile_photo: Optional[str] = None
    
    # Skills and qualifications
    skills: UserSkills = UserSkills()
    qualification_level: QualificationLevel = QualificationLevel.BEGINNER
    verified_languages: List[str] = []
    preferred_data_types: List[str] = []
    annotation_capabilities: List[str] = []
    
    # Availability
    timezone: str = "UTC"
    availability_hours: AvailabilityHours = AvailabilityHours()
    
    # Status
    is_active: bool = True
    is_verified: bool = False
    verification_documents: List[str] = []
    
    # Timestamps
    created_at: datetime = Field(default_factory=lambda: datetime.utcnow())
    last_login: Optional[datetime] = None
    last_updated: datetime = Field(default_factory=lambda: datetime.utcnow())
    
    class Settings:
        collection = "users"


class DataTypeStats(BaseModel):
    text: Dict[str, Any] = {}
    audio: Dict[str, Any] = {}
    image: Dict[str, Any] = {}
    video: Dict[str, Any] = {}


class UserStats(Document):
    user_id: Indexed(str, unique=True) # type: ignore
    
    # Basic counters
    total_contributions: int = 0
    total_validations: int = 0
    accepted_contributions: int = 0
    rejected_contributions: int = 0
    
    # Quality metrics
    overall_accuracy: float = 0.0
    average_task_time: float = 0.0
    quality_scores: List[float] = []
    consistency_rating: float = 0.0
    reliability_score: float = 0.0
    streak_days: int = 0
    
    # Detailed stats
    data_type_stats: DataTypeStats = DataTypeStats()
    annotation_type_stats: Dict[str, Any] = {}
    monthly_breakdown: Dict[str, Any] = {}
    
    # Achievements
    badges_earned: List[str] = []
    certifications: List[Dict[str, Any]] = []
    
    last_updated: datetime = Field(default_factory=lambda: datetime.utcnow())
    
    class Settings:
        collection = "user_stats"


class Session(Document):
    user_id: str
    session_token: Indexed(str, unique=True) # type: ignore
    refresh_token: str
    ip_address: str
    user_agent: Optional[str] = None
    device_info: Optional[Dict[str, Any]] = None
    
    is_active: bool = True
    last_activity: datetime = Field(default_factory=lambda: datetime.utcnow())
    created_at: datetime = Field(default_factory=lambda: datetime.utcnow())
    expires_at: datetime
    logged_out_at: Optional[datetime] = None
    
    class Settings:
        collection = "sessions"
