from beanie import Document, Indexed
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum


class OrganizationType(str, Enum):
    COMPANY = "company"
    UNIVERSITY = "university"
    RESEARCH_INSTITUTE = "research_institute"
    GOVERNMENT = "government"
    NON_PROFIT = "non_profit"
    INDIVIDUAL = "individual"


class SubscriptionTier(str, Enum):
    FREE = "free"
    BASIC = "basic"
    PRO = "pro"
    ENTERPRISE = "enterprise"


class Organization(Document):
    org_id: Indexed(str, unique=True) # type: ignore
    name: str
    display_name: Optional[str] = None
    description: Optional[str] = None
    
    # Organization details
    type: OrganizationType = OrganizationType.COMPANY
    industry: Optional[str] = None
    size: Optional[str] = None  # startup, small, medium, large, enterprise
    
    # Contact information
    email: Optional[str] = None
    phone: Optional[str] = None
    website: Optional[str] = None
    address: Dict[str, str] = {}
    
    # Branding
    logo_url: Optional[str] = None
    brand_colors: Dict[str, str] = {}
    
    # Subscription and billing
    subscription_tier: SubscriptionTier = SubscriptionTier.FREE
    billing_email: Optional[str] = None
    tax_id: Optional[str] = None
    
    # Members
    owner_id: str  # user ID
    admin_ids: List[str] = []
    member_ids: List[str] = []
    
    # Settings
    settings: Dict[str, Any] = {}
    features_enabled: List[str] = []
    
    # Status
    is_active: bool = True
    is_verified: bool = False
    verification_documents: List[str] = []
    
    # Timestamps
    created_at: datetime = Field(default_factory=lambda: datetime.utcnow())
    updated_at: datetime = Field(default_factory=lambda: datetime.utcnow())
    
    class Settings:
        collection = "organizations"


class NotificationType(str, Enum):
    SYSTEM = "system"
    PROJECT = "project"
    TASK = "task"
    VALIDATION = "validation"
    ACHIEVEMENT = "achievement"
    PAYMENT = "payment"
    SECURITY = "security"
    REMINDER = "reminder"


class NotificationPriority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"


class Notification(Document):
    notification_id: Indexed(str, unique=True) # type: ignore
    user_id: str
    
    # Notification details
    type: NotificationType
    title: str
    message: str
    priority: NotificationPriority = NotificationPriority.MEDIUM
    
    # Content
    data: Dict[str, Any] = {}  # additional data for the notification
    action_url: Optional[str] = None
    action_text: Optional[str] = None
    
    # Delivery channels
    channels: List[str] = ["in_app"]  # in_app, email, sms, push
    
    # Status
    is_read: bool = False
    is_archived: bool = False
    read_at: Optional[datetime] = None
    
    # Expiration
    expires_at: Optional[datetime] = None
    
    # Timestamps
    created_at: datetime = Field(default_factory=lambda: datetime.utcnow())
    sent_at: Optional[datetime] = None
    
    class Settings:
        collection = "notifications"


class ConfigurationType(str, Enum):
    SYSTEM = "system"
    PROJECT = "project"
    USER = "user"
    ORGANIZATION = "organization"


class Configuration(Document):
    config_id: Indexed(str, unique=True) # type: ignore
    type: ConfigurationType
    owner_id: Optional[str] = None  # user_id or org_id
    
    # Configuration
    key: str
    value: Any
    data_type: str = "string"  # string, int, float, bool, json, list
    
    # Metadata
    description: Optional[str] = None
    category: Optional[str] = None
    tags: List[str] = []
    
    # Access control
    is_public: bool = False
    is_editable: bool = True
    requires_restart: bool = False
    
    # Validation
    validation_rules: Dict[str, Any] = {}
    default_value: Any = None
    
    # Timestamps
    created_at: datetime = Field(default_factory=lambda: datetime.utcnow())
    updated_at: datetime = Field(default_factory=lambda: datetime.utcnow())
    
    class Settings:
        collection = "configurations"


class ActivityType(str, Enum):
    USER_LOGIN = "user_login"
    USER_LOGOUT = "user_logout"
    PROJECT_CREATED = "project_created"
    PROJECT_UPDATED = "project_updated"
    TASK_ASSIGNED = "task_assigned"
    TASK_COMPLETED = "task_completed"
    ANNOTATION_SUBMITTED = "annotation_submitted"
    VALIDATION_COMPLETED = "validation_completed"
    FILE_UPLOADED = "file_uploaded"
    SYSTEM_ERROR = "system_error"


class ActivityLog(Document):
    log_id: Indexed(str, unique=True) # type: ignore
    
    # Activity details
    activity_type: ActivityType
    user_id: Optional[str] = None
    organization_id: Optional[str] = None
    
    # Context
    resource_type: Optional[str] = None  # project, task, file, etc.
    resource_id: Optional[str] = None
    
    # Details
    description: str
    details: Dict[str, Any] = {}
    
    # Technical details
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    session_id: Optional[str] = None
    
    # Results
    success: bool = True
    error_message: Optional[str] = None
    
    # Timestamp
    timestamp: datetime = Field(default_factory=lambda: datetime.utcnow())
    
    class Settings:
        collection = "activity_logs"


class APIUsage(Document):
    usage_id: Indexed(str, unique=True) # type: ignore
    user_id: Optional[str] = None
    organization_id: Optional[str] = None
    api_key_id: Optional[str] = None
    
    # Request details
    endpoint: str
    method: str
    status_code: int
    response_time: float  # milliseconds
    
    # Data usage
    request_size: Optional[int] = None  # bytes
    response_size: Optional[int] = None  # bytes
    
    # Rate limiting
    rate_limit_hit: bool = False
    quota_remaining: Optional[int] = None
    
    # Timestamp
    timestamp: datetime = Field(default_factory=lambda: datetime.utcnow())
    
    class Settings:
        collection = "api_usage"


class SystemMetrics(Document):
    metric_id: Indexed(str, unique=True) # type: ignore
    
    # System resources
    cpu_usage: Optional[float] = None
    memory_usage: Optional[float] = None
    disk_usage: Optional[float] = None
    network_usage: Optional[Dict[str, float]] = None
    
    # Database metrics
    db_connections: Optional[int] = None
    db_query_time: Optional[float] = None
    db_size: Optional[int] = None
    
    # Application metrics
    active_users: Optional[int] = None
    active_sessions: Optional[int] = None
    tasks_in_progress: Optional[int] = None
    queue_size: Optional[int] = None
    
    # Performance metrics
    avg_response_time: Optional[float] = None
    error_rate: Optional[float] = None
    throughput: Optional[float] = None
    
    # Custom metrics
    custom_metrics: Dict[str, Any] = {}
    
    # Timestamp
    recorded_at: datetime = Field(default_factory=lambda: datetime.utcnow())
    
    class Settings:
        collection = "system_metrics"
