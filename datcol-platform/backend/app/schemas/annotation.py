from beanie import Document, Indexed
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any, Union
from datetime import datetime
from enum import Enum


class AnnotationType(str, Enum):
    # Text Annotation Types (10 types)
    TRANSLATION = "translation"
    TRANSLITERATION = "transliteration"
    TRANSCRIPTION = "transcription"
    SENTIMENT_ANALYSIS = "sentiment_analysis"
    ENTITY_EXTRACTION = "entity_extraction"
    TEXT_CLASSIFICATION = "text_classification"
    GRAMMAR_CORRECTION = "grammar_correction"
    SUMMARIZATION = "summarization"
    KEYWORD_EXTRACTION = "keyword_extraction"
    LANGUAGE_DETECTION = "language_detection"
    
    # Audio Annotation Types (9 types)
    SPEECH_TRANSCRIPTION = "speech_transcription"
    SPEAKER_IDENTIFICATION = "speaker_identification"
    AUDIO_LANGUAGE_DETECTION = "audio_language_detection"
    AUDIO_TRANSLATION = "audio_translation"
    EMOTION_RECOGNITION = "emotion_recognition"
    AUDIO_QUALITY_RATING = "audio_quality_rating"
    NOISE_LEVEL_ASSESSMENT = "noise_level_assessment"
    MUSIC_TRANSCRIPTION = "music_transcription"
    SOUND_CLASSIFICATION = "sound_classification"
    
    # Image Annotation Types (9 types)
    OBJECT_DETECTION = "object_detection"
    IMAGE_CLASSIFICATION = "image_classification"
    IMAGE_CAPTIONING = "image_captioning"
    OCR_TEXT_EXTRACTION = "ocr_text_extraction"
    FACIAL_RECOGNITION = "facial_recognition"
    SCENE_DESCRIPTION = "scene_description"
    COLOR_ANALYSIS = "color_analysis"
    QUALITY_ASSESSMENT = "quality_assessment"
    CONTENT_MODERATION = "content_moderation"
    
    # Video Annotation Types (9 types)
    VIDEO_TRANSCRIPTION = "video_transcription"
    ACTION_RECOGNITION = "action_recognition"
    OBJECT_TRACKING = "object_tracking"
    SCENE_SEGMENTATION = "scene_segmentation"
    SUBTITLE_CREATION = "subtitle_creation"
    VIDEO_CLASSIFICATION = "video_classification"
    FACE_DETECTION = "face_detection"
    MOTION_ANALYSIS = "motion_analysis"
    VIDEO_SUMMARIZATION = "video_summarization"
    
    # LLM & AI Model Training Types (8 types) - PREMIUM FEATURE
    RESPONSE_RANKING = "response_ranking"
    RESPONSE_QUALITY_SCORING = "response_quality_scoring"
    INSTRUCTION_FOLLOWING = "instruction_following"
    CONVERSATION_QUALITY = "conversation_quality"
    SAFETY_HARM_DETECTION = "safety_harm_detection"
    CULTURAL_APPROPRIATENESS = "cultural_appropriateness"
    CREATIVE_CONTENT_EVALUATION = "creative_content_evaluation"
    PROMPT_QUALITY_ASSESSMENT = "prompt_quality_assessment"
    
    # Legacy/Additional Types
    TEXT_EXTRACTION = "text_extraction"
    NAMED_ENTITY_RECOGNITION = "named_entity_recognition"
    IMAGE_SEGMENTATION = "image_segmentation"
    AUDIO_CLASSIFICATION = "audio_classification"
    VIDEO_SEGMENTATION = "video_segmentation"
    CUSTOM = "custom"


class AnnotationStatus(str, Enum):
    DRAFT = "draft"
    SUBMITTED = "submitted"
    VALIDATED = "validated"
    REJECTED = "rejected"
    ACCEPTED = "accepted"
    PENDING_REVIEW = "pending_review"


class AnnotationQuality(str, Enum):
    POOR = "poor"
    FAIR = "fair"
    GOOD = "good"
    EXCELLENT = "excellent"


class BoundingBox(BaseModel):
    x: float
    y: float
    width: float
    height: float
    confidence: Optional[float] = None


class Point(BaseModel):
    x: float
    y: float


class Polygon(BaseModel):
    points: List[Point]
    confidence: Optional[float] = None


class TextSpan(BaseModel):
    start: int
    end: int
    text: str
    confidence: Optional[float] = None


class TimeRange(BaseModel):
    start_time: float  # seconds
    end_time: float    # seconds
    confidence: Optional[float] = None


class AnnotationData(BaseModel):
    # Dynamic annotation results based on project requirements
    annotation_results: Dict[str, Dict[str, Any]] = {}  # e.g., {"translation": {"result": "...", "confidence": 95, "time_spent": 3, "notes": "..."}}
    
    # Text annotations
    labels: List[str] = []
    entities: List[Dict[str, Any]] = []
    text_spans: List[TextSpan] = []
    
    # Image annotations
    bounding_boxes: List[BoundingBox] = []
    polygons: List[Polygon] = []
    keypoints: List[Point] = []
    
    # Audio/Video annotations
    time_ranges: List[TimeRange] = []
    transcription: Optional[str] = None
    
    # LLM-specific annotation data
    response_comparisons: List[Dict[str, Any]] = []  # For response ranking tasks
    quality_scores: Dict[str, float] = {}  # Multi-dimensional quality ratings
    instruction_compliance: Dict[str, bool] = {}  # Requirement fulfillment tracking
    conversation_metrics: Dict[str, float] = {}  # Multi-turn dialogue scores
    safety_flags: List[str] = []  # Safety and harm indicators
    cultural_markers: Dict[str, Any] = {}  # Cultural appropriateness data
    creative_metrics: Dict[str, float] = {}  # Creative content evaluation
    prompt_improvements: List[str] = []  # Suggested prompt enhancements
    
    # Generic annotation data
    classifications: Dict[str, Any] = {}
    attributes: Dict[str, Any] = {}
    custom_data: Dict[str, Any] = {}
    
    # Quality indicators
    confidence: Optional[float] = None
    difficulty: Optional[int] = None
    notes: Optional[str] = None


class Annotation(Document):
    annotation_id: Indexed(str, unique=True) # type: ignore
    task_id: str
    project_id: str
    sample_id: str
    user_id: str  # annotator
    
    # Annotation details
    annotation_type: AnnotationType
    data: AnnotationData
    
    # Metadata
    version: int = 1
    parent_annotation_id: Optional[str] = None  # for revisions
    
    # Status and quality
    status: AnnotationStatus = AnnotationStatus.DRAFT
    quality_rating: Optional[AnnotationQuality] = None
    quality_score: Optional[float] = None
    
    # Time tracking
    time_spent: Optional[int] = None  # minutes
    started_at: Optional[datetime] = None
    submitted_at: Optional[datetime] = None
    
    # Review and feedback
    reviewer_id: Optional[str] = None
    review_notes: Optional[str] = None
    feedback: Optional[str] = None
    
    # Revision tracking
    is_revision: bool = False
    revision_count: int = 0
    revision_reason: Optional[str] = None
    
    # Device and context
    device_info: Optional[Dict[str, Any]] = None
    annotation_tool_version: Optional[str] = None
    
    # Timestamps
    created_at: datetime = Field(default_factory=lambda: datetime.utcnow())
    updated_at: datetime = Field(default_factory=lambda: datetime.utcnow())
    
    class Settings:
        collection = "annotations"


class ValidationResult(BaseModel):
    is_valid: bool
    confidence: float
    issues: List[str] = []
    suggestions: List[str] = []
    quality_score: Optional[float] = None


class Validation(Document):
    validation_id: Indexed(str, unique=True) # type: ignore
    annotation_id: str
    validator_id: str
    project_id: str
    
    # Validation result
    result: ValidationResult
    
    # Validation details
    validation_type: str = "manual"  # manual, automatic, consensus
    validation_criteria: List[str] = []
    
    # Quality assessment
    accuracy_score: Optional[float] = None
    completeness_score: Optional[float] = None
    consistency_score: Optional[float] = None
    
    # Feedback
    feedback: Optional[str] = None
    suggested_corrections: Optional[Dict[str, Any]] = None
    
    # Time tracking
    time_spent: Optional[int] = None  # minutes
    
    # Timestamps
    created_at: datetime = Field(default_factory=lambda: datetime.utcnow())
    validated_at: datetime = Field(default_factory=lambda: datetime.utcnow())
    
    class Settings:
        collection = "validations"


class ConsensusAnnotation(Document):
    consensus_id: Indexed(str, unique=True) # type: ignore
    task_id: str
    project_id: str
    sample_id: str
    
    # Consensus details
    annotation_ids: List[str]  # participating annotations
    consensus_data: AnnotationData
    
    # Consensus metrics
    agreement_score: float
    confidence_score: float
    participant_count: int
    
    # Method
    consensus_method: str = "majority_vote"  # majority_vote, weighted_average, expert_decision
    algorithm_version: Optional[str] = None
    
    # Quality
    quality_score: Optional[float] = None
    is_final: bool = False
    
    # Review
    reviewed_by: Optional[str] = None
    review_notes: Optional[str] = None
    
    # Timestamps
    created_at: datetime = Field(default_factory=lambda: datetime.utcnow())
    finalized_at: Optional[datetime] = None
    
    class Settings:
        collection = "consensus_annotations"


class AnnotationHistory(Document):
    annotation_id: str
    user_id: str
    
    # Change details
    action: str  # created, updated, submitted, validated, rejected
    changes: Dict[str, Any] = {}
    previous_state: Optional[Dict[str, Any]] = None
    
    # Context
    reason: Optional[str] = None
    automated: bool = False
    
    # Timestamp
    timestamp: datetime = Field(default_factory=lambda: datetime.utcnow())
    
    class Settings:
        collection = "annotation_history"
