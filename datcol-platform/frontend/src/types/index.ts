// User Types
export enum UserRole {
  ADMIN = 'admin',
  VALIDATOR = 'validator',
  ANNOTATOR = 'annotator'
}

export interface UserSkills {
  languages: string[];
  domains: string[];
  specializations: string[];
}

export interface User {
  id: string;
  username: string;
  email: string;
  fname: string;
  lname: string;
  role: UserRole[];
  bio?: string;
  skills?: UserSkills;
  languages?: string[];
  is_active: boolean;
  created_at: string;
  last_login?: string;
  availability?: string;
}

export interface LoginCredentials {
  username: string;
  password: string;
}

export interface RegisterData {
  fname: string;
  lname: string;
  username: string;
  email: string;
  password: string;
  role: UserRole;
  bio?: string;
}

export interface AuthToken {
  access_token: string;
  token_type: string;
  expires_in: number;
  user: User;
}

// Project Types
export enum DataType {
  TEXT = 'text',
  IMAGE = 'image', 
  AUDIO = 'audio',
  VIDEO = 'video'
}

export enum ProjectStatus {
  DRAFT = 'draft',
  ACTIVE = 'active',
  COMPLETED = 'completed',
  ARCHIVED = 'archived'
}

export interface AnnotationRequirement {
  type: string;
  required: boolean;
  instructions: string;
}

export interface QualityControl {
  requires_validation: boolean;
  min_agreement_score: number;
  max_annotations_per_sample: number;
}

export interface Project {
  id: string;
  name: string;
  description: string;
  data_type: DataType;
  annotation_requirements: AnnotationRequirement[];
  quality_control: QualityControl;
  status: ProjectStatus;
  created_by: string;
  created_at: string;
  updated_at: string;
  deadline?: string;
}

// Annotation Types
export enum AnnotationType {
  // Traditional annotation types
  CLASSIFICATION = 'classification',
  TEXT_CLASSIFICATION = 'text_classification',
  SENTIMENT_ANALYSIS = 'sentiment_analysis',
  NAMED_ENTITY_RECOGNITION = 'named_entity_recognition',
  POS_TAGGING = 'pos_tagging',
  RELATION_EXTRACTION = 'relation_extraction',
  SUMMARIZATION = 'summarization',
  TRANSLATION = 'translation',
  TRANSCRIPTION = 'transcription',
  QUESTION_ANSWERING = 'question_answering',
  IMAGE_CLASSIFICATION = 'image_classification',
  OBJECT_DETECTION = 'object_detection',
  SEMANTIC_SEGMENTATION = 'semantic_segmentation',
  INSTANCE_SEGMENTATION = 'instance_segmentation',
  KEYPOINT_DETECTION = 'keypoint_detection',
  OCR = 'ocr',
  BOUNDING_BOX = 'bounding_box',
  POLYGON_ANNOTATION = 'polygon_annotation',
  AUDIO_CLASSIFICATION = 'audio_classification',
  SPEECH_RECOGNITION = 'speech_recognition',
  AUDIO_SEGMENTATION = 'audio_segmentation',
  MUSIC_TAGGING = 'music_tagging',
  SPEAKER_IDENTIFICATION = 'speaker_identification',
  EMOTION_RECOGNITION = 'emotion_recognition',
  VIDEO_CLASSIFICATION = 'video_classification',
  ACTION_RECOGNITION = 'action_recognition',
  OBJECT_TRACKING = 'object_tracking',
  SCENE_SEGMENTATION = 'scene_segmentation',
  TEMPORAL_ANNOTATION = 'temporal_annotation',
  VIDEO_SUMMARIZATION = 'video_summarization',
  GESTURE_RECOGNITION = 'gesture_recognition',
  FACIAL_EXPRESSION = 'facial_expression',
  BIOMETRIC_ANNOTATION = 'biometric_annotation',
  MEDICAL_ANNOTATION = 'medical_annotation',
  CUSTOM_LABELING = 'custom_labeling',
  DATA_VALIDATION = 'data_validation',
  CONTENT_MODERATION = 'content_moderation',
  
  // LLM annotation types (Premium/v2)
  LLM_TEXT_ANALYSIS = 'llm_text_analysis',
  LLM_CODE_REVIEW = 'llm_code_review',
  LLM_CREATIVE_WRITING = 'llm_creative_writing',
  LLM_REASONING = 'llm_reasoning',
  LLM_FACTUAL_VERIFICATION = 'llm_factual_verification',
  LLM_INSTRUCTION_FOLLOWING = 'llm_instruction_following',
  LLM_CONVERSATION = 'llm_conversation',
  LLM_MULTIMODAL = 'llm_multimodal'
}

export enum AnnotationStatus {
  PENDING = 'pending',
  IN_PROGRESS = 'in_progress',
  COMPLETED = 'completed',
  VALIDATED = 'validated',
  REJECTED = 'rejected',
  REQUIRES_REVIEW = 'requires_review'
}

export interface Annotation {
  id: string;
  task_id: string;
  annotator_id: string;
  annotation_type: AnnotationType;
  content: any; // JSON object containing the annotation data
  status: AnnotationStatus;
  created_at: string;
  updated_at: string;
  validated_by?: string;
  validation_notes?: string;
}

// Task Types
export interface Task {
  id: string;
  project_id: string;
  sample_id: string;
  assigned_to: string;
  annotation_type: AnnotationType;
  status: AnnotationStatus;
  priority: number;
  created_at: string;
  deadline?: string;
}

// API Response Types
export interface ApiResponse<T> {
  data?: T;
  message: string;
  success: boolean;
}

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  size: number;
  pages: number;
}

// UI State Types
export interface AuthState {
  user: User | null;
  token: string | null;
  isAuthenticated: boolean;
  isLoading: boolean;
}

export interface ProjectStats {
  total_samples: number;
  completed_annotations: number;
  pending_annotations: number;
  validation_required: number;
  completion_percentage: number;
}
