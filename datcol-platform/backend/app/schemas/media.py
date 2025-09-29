from beanie import Document, Indexed
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum


class MediaType(str, Enum):
    IMAGE = "image"
    AUDIO = "audio"
    VIDEO = "video"
    TEXT = "text"
    DOCUMENT = "document"


class ProcessingStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    QUARANTINED = "quarantined"


class StorageType(str, Enum):
    LOCAL = "local"
    S3 = "s3"
    AZURE = "azure"
    GCS = "gcs"


class ImageMetadata(BaseModel):
    width: Optional[int] = None
    height: Optional[int] = None
    channels: Optional[int] = None
    format: Optional[str] = None
    color_space: Optional[str] = None
    dpi: Optional[tuple] = None
    has_transparency: Optional[bool] = None
    compression: Optional[str] = None


class AudioMetadata(BaseModel):
    duration: Optional[float] = None  # seconds
    sample_rate: Optional[int] = None
    channels: Optional[int] = None
    bit_depth: Optional[int] = None
    format: Optional[str] = None
    codec: Optional[str] = None
    bitrate: Optional[int] = None
    language: Optional[str] = None


class VideoMetadata(BaseModel):
    duration: Optional[float] = None  # seconds
    width: Optional[int] = None
    height: Optional[int] = None
    fps: Optional[float] = None
    format: Optional[str] = None
    video_codec: Optional[str] = None
    audio_codec: Optional[str] = None
    bitrate: Optional[int] = None
    has_audio: Optional[bool] = None
    has_subtitles: Optional[bool] = None


class TextMetadata(BaseModel):
    word_count: Optional[int] = None
    character_count: Optional[int] = None
    language: Optional[str] = None
    encoding: Optional[str] = None
    readability_score: Optional[float] = None


class ProcessingResult(BaseModel):
    status: ProcessingStatus
    started_at: datetime
    completed_at: Optional[datetime] = None
    duration: Optional[float] = None  # seconds
    error_message: Optional[str] = None
    warnings: List[str] = []
    
    # Processing outputs
    thumbnails: List[str] = []
    previews: List[str] = []
    extracted_text: Optional[str] = None
    features: Dict[str, Any] = {}


class SecurityScan(BaseModel):
    scanned_at: datetime
    is_safe: bool
    threats_detected: List[str] = []
    virus_scan_result: Optional[str] = None
    content_safety_score: Optional[float] = None
    warnings: List[str] = []


class MediaFile(Document):
    file_id: Indexed(str, unique=True) # type: ignore
    project_id: str
    sample_id: Optional[str] = None
    uploaded_by: str  # user ID
    
    # File information
    filename: str
    original_filename: str
    file_path: str
    file_url: Optional[str] = None
    file_size: int
    mime_type: str
    media_type: MediaType
    
    # Storage information
    storage_type: StorageType = StorageType.LOCAL
    storage_location: str
    storage_bucket: Optional[str] = None
    cdn_url: Optional[str] = None
    
    # File integrity
    checksum: str  # SHA-256
    hash_algorithm: str = "sha256"
    is_corrupted: bool = False
    
    # Metadata
    image_metadata: Optional[ImageMetadata] = None
    audio_metadata: Optional[AudioMetadata] = None
    video_metadata: Optional[VideoMetadata] = None
    text_metadata: Optional[TextMetadata] = None
    custom_metadata: Dict[str, Any] = {}
    
    # Processing
    processing_result: Optional[ProcessingResult] = None
    thumbnails: List[str] = []
    previews: List[str] = []
    
    # Security
    security_scan: Optional[SecurityScan] = None
    is_quarantined: bool = False
    quarantine_reason: Optional[str] = None
    
    # Access control
    is_public: bool = False
    access_permissions: Dict[str, List[str]] = {}  # user_id: [permissions]
    
    # Timestamps
    uploaded_at: datetime = Field(default_factory=lambda: datetime.utcnow())
    last_accessed: Optional[datetime] = None
    expires_at: Optional[datetime] = None
    
    # Usage tracking
    download_count: int = 0
    view_count: int = 0
    
    class Settings:
        collection = "media_files"


class FileVersion(Document):
    file_id: str
    version_number: int
    
    # Version information
    file_path: str
    file_size: int
    checksum: str
    
    # Change information
    created_by: str  # user ID
    change_reason: Optional[str] = None
    changes_summary: Optional[str] = None
    
    # Metadata
    metadata_diff: Dict[str, Any] = {}
    processing_result: Optional[ProcessingResult] = None
    
    # Timestamps
    created_at: datetime = Field(default_factory=lambda: datetime.utcnow())
    
    class Settings:
        collection = "file_versions"


class FileDownload(Document):
    file_id: str
    downloaded_by: str  # user ID
    
    # Download details
    download_method: str = "direct"  # direct, api, batch
    user_agent: Optional[str] = None
    ip_address: Optional[str] = None
    
    # Context
    project_id: Optional[str] = None
    task_id: Optional[str] = None
    download_reason: Optional[str] = None
    
    # Tracking
    file_size_downloaded: Optional[int] = None
    download_duration: Optional[float] = None  # seconds
    success: bool = True
    error_message: Optional[str] = None
    
    # Timestamp
    downloaded_at: datetime = Field(default_factory=lambda: datetime.utcnow())
    
    class Settings:
        collection = "file_downloads"


class MediaProcessingJob(Document):
    job_id: Indexed(str, unique=True) # type: ignore
    file_id: str
    project_id: str
    
    # Job details
    job_type: str  # thumbnail, preview, extraction, analysis
    priority: int = 1  # 1-5 scale
    
    # Configuration
    parameters: Dict[str, Any] = {}
    output_format: Optional[str] = None
    quality_settings: Dict[str, Any] = {}
    
    # Status
    status: ProcessingStatus = ProcessingStatus.PENDING
    progress_percentage: float = 0.0
    
    # Execution
    worker_id: Optional[str] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    duration: Optional[float] = None
    
    # Results
    output_files: List[str] = []
    error_message: Optional[str] = None
    logs: List[str] = []
    
    # Resource usage
    cpu_time: Optional[float] = None
    memory_used: Optional[int] = None  # MB
    
    # Timestamps
    created_at: datetime = Field(default_factory=lambda: datetime.utcnow())
    
    class Settings:
        collection = "media_processing_jobs"
