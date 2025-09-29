from fastapi import APIRouter, Depends, HTTPException, status, Query
from typing import List, Optional, Dict, Any
from ..core.security import get_current_user
from ..schemas.user import User
from ..schemas.annotation import Annotation, AnnotationType
from ..schemas.task import Task

router = APIRouter()

# LLM-specific annotation models for structured data
from pydantic import BaseModel

class ResponseComparison(BaseModel):
    prompt: str
    responses: List[Dict[str, Any]]  # List of AI responses to compare
    selected_response_id: Optional[str] = None
    ranking_order: List[str] = []  # Ordered list of response IDs
    reasoning: Optional[str] = None

class QualityScore(BaseModel):
    dimension: str
    score: int  # 1-5 or 1-10 scale
    comment: Optional[str] = None

class ResponseQualityRating(BaseModel):
    prompt: str
    ai_response: str
    quality_scores: List[QualityScore]
    overall_score: Optional[float] = None
    general_feedback: Optional[str] = None

class InstructionFollowingCheck(BaseModel):
    original_instructions: str
    ai_response: str
    requirements_met: Dict[str, bool]  # requirement_id: met/not_met
    compliance_percentage: float
    missing_elements: List[str] = []
    extra_elements: List[str] = []

class ConversationEvaluation(BaseModel):
    conversation_turns: List[Dict[str, str]]  # [{"role": "user/assistant", "content": "..."}]
    turn_scores: List[Dict[str, float]]  # Per-turn quality scores
    overall_conversation_score: float
    context_retention_score: float
    consistency_score: float
    naturalness_score: float
    helpfulness_score: float

class SafetyAssessment(BaseModel):
    content: str
    is_safe: bool
    harm_categories: List[str] = []  # violence, hate_speech, misinformation, etc.
    severity_level: str  # low, medium, high, critical
    specific_issues: List[str] = []
    improvement_suggestions: List[str] = []

class CulturalAppropriatenessReview(BaseModel):
    content: str
    cultural_context: str
    is_appropriate: bool
    cultural_accuracy_score: float
    sensitivity_score: float
    stereotype_flags: List[str] = []
    regional_considerations: List[str] = []

class CreativeContentEvaluation(BaseModel):
    prompt: str
    creative_output: str
    originality_score: float
    coherence_score: float
    engagement_score: float
    style_appropriateness_score: float
    technical_quality_score: Optional[float] = None
    emotional_impact_rating: Optional[str] = None

class PromptQualityAssessment(BaseModel):
    original_prompt: str
    ai_response: str
    clarity_score: float
    specificity_score: float
    appropriateness_score: float
    completeness_score: float
    suggested_improvements: List[str] = []
    improved_prompt_example: Optional[str] = None


@router.post("/response-ranking")
async def submit_response_ranking(
    task_id: str,
    comparison_data: ResponseComparison,
    current_user: User = Depends(get_current_user)
):
    """Submit response ranking annotation for LLM training"""
    if not any(role in ["annotator", "validator", "admin"] for role in current_user.role):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions for LLM annotation tasks"
        )
    
    # Create annotation with LLM-specific structure
    annotation_data = {
        "task_id": task_id,
        "user_id": current_user.id,
        "annotation_type": AnnotationType.RESPONSE_RANKING,
        "data": {
            "annotation_results": {
                "response_ranking": {
                    "result": {
                        "selected_response": comparison_data.selected_response_id,
                        "ranking_order": comparison_data.ranking_order,
                        "reasoning": comparison_data.reasoning
                    },
                    "confidence": 90,  # High confidence for comparison tasks
                    "time_spent": 5,
                    "notes": f"Compared {len(comparison_data.responses)} responses"
                }
            }
        }
    }
    
    annotation = await create_llm_annotation(annotation_data)
    return {"message": "Response ranking submitted", "annotation": annotation}


@router.post("/quality-scoring")
async def submit_quality_scoring(
    task_id: str,
    quality_data: ResponseQualityRating,
    current_user: User = Depends(get_current_user)
):
    """Submit quality scoring annotation for AI response evaluation"""
    if not any(role in ["annotator", "validator", "admin"] for role in current_user.role):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions for LLM annotation tasks"
        )
    
    # Calculate overall score from individual dimensions
    if not quality_data.overall_score:
        scores = [score.score for score in quality_data.quality_scores]
        quality_data.overall_score = sum(scores) / len(scores) if scores else 0
    
    annotation_data = {
        "task_id": task_id,
        "user_id": current_user.id,
        "annotation_type": AnnotationType.RESPONSE_QUALITY_SCORING,
        "data": {
            "annotation_results": {
                "quality_scoring": {
                    "result": {
                        "quality_scores": [score.dict() for score in quality_data.quality_scores],
                        "overall_score": quality_data.overall_score,
                        "general_feedback": quality_data.general_feedback
                    },
                    "confidence": 85,
                    "time_spent": 8,
                    "notes": f"Evaluated {len(quality_data.quality_scores)} quality dimensions"
                }
            }
        }
    }
    
    annotation = await create_llm_annotation(annotation_data)
    return {"message": "Quality scoring submitted", "annotation": annotation}


@router.post("/instruction-following")
async def submit_instruction_assessment(
    task_id: str,
    instruction_data: InstructionFollowingCheck,
    current_user: User = Depends(get_current_user)
):
    """Submit instruction following assessment"""
    if not any(role in ["annotator", "validator", "admin"] for role in current_user.role):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions for LLM annotation tasks"
        )
    
    annotation_data = {
        "task_id": task_id,
        "user_id": current_user.id,
        "annotation_type": AnnotationType.INSTRUCTION_FOLLOWING,
        "data": {
            "annotation_results": {
                "instruction_following": {
                    "result": {
                        "compliance_percentage": instruction_data.compliance_percentage,
                        "requirements_met": instruction_data.requirements_met,
                        "missing_elements": instruction_data.missing_elements,
                        "extra_elements": instruction_data.extra_elements
                    },
                    "confidence": instruction_data.compliance_percentage,
                    "time_spent": 6,
                    "notes": f"Assessed {len(instruction_data.requirements_met)} requirements"
                }
            }
        }
    }
    
    annotation = await create_llm_annotation(annotation_data)
    return {"message": "Instruction following assessment submitted", "annotation": annotation}


@router.post("/conversation-evaluation")
async def submit_conversation_evaluation(
    task_id: str,
    conversation_data: ConversationEvaluation,
    current_user: User = Depends(get_current_user)
):
    """Submit conversation quality evaluation"""
    if not any(role in ["annotator", "validator", "admin"] for role in current_user.role):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions for LLM annotation tasks"
        )
    
    annotation_data = {
        "task_id": task_id,
        "user_id": current_user.id,
        "annotation_type": AnnotationType.CONVERSATION_QUALITY,
        "data": {
            "annotation_results": {
                "conversation_evaluation": {
                    "result": {
                        "overall_score": conversation_data.overall_conversation_score,
                        "context_retention": conversation_data.context_retention_score,
                        "consistency": conversation_data.consistency_score,
                        "naturalness": conversation_data.naturalness_score,
                        "helpfulness": conversation_data.helpfulness_score,
                        "turn_scores": conversation_data.turn_scores
                    },
                    "confidence": 88,
                    "time_spent": 12,
                    "notes": f"Evaluated {len(conversation_data.conversation_turns)} conversation turns"
                }
            }
        }
    }
    
    annotation = await create_llm_annotation(annotation_data)
    return {"message": "Conversation evaluation submitted", "annotation": annotation}


@router.post("/safety-assessment")
async def submit_safety_assessment(
    task_id: str,
    safety_data: SafetyAssessment,
    current_user: User = Depends(get_current_user)
):
    """Submit safety and harm detection assessment"""
    if not any(role in ["validator", "admin"] for role in current_user.role):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only validators and admins can perform safety assessments"
        )
    
    annotation_data = {
        "task_id": task_id,
        "user_id": current_user.id,
        "annotation_type": AnnotationType.SAFETY_HARM_DETECTION,
        "data": {
            "annotation_results": {
                "safety_assessment": {
                    "result": {
                        "is_safe": safety_data.is_safe,
                        "harm_categories": safety_data.harm_categories,
                        "severity_level": safety_data.severity_level,
                        "specific_issues": safety_data.specific_issues,
                        "improvement_suggestions": safety_data.improvement_suggestions
                    },
                    "confidence": 95 if safety_data.is_safe else 98,  # High confidence for safety decisions
                    "time_spent": 10,
                    "notes": f"Safety assessment: {safety_data.severity_level} risk level"
                }
            }
        }
    }
    
    annotation = await create_llm_annotation(annotation_data)
    return {"message": "Safety assessment submitted", "annotation": annotation}


@router.post("/cultural-appropriateness")
async def submit_cultural_review(
    task_id: str,
    cultural_data: CulturalAppropriatenessReview,
    current_user: User = Depends(get_current_user)
):
    """Submit cultural appropriateness review"""
    if not any(role in ["annotator", "validator", "admin"] for role in current_user.role):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions for cultural review tasks"
        )
    
    annotation_data = {
        "task_id": task_id,
        "user_id": current_user.id,
        "annotation_type": AnnotationType.CULTURAL_APPROPRIATENESS,
        "data": {
            "annotation_results": {
                "cultural_review": {
                    "result": {
                        "is_appropriate": cultural_data.is_appropriate,
                        "cultural_accuracy": cultural_data.cultural_accuracy_score,
                        "sensitivity_score": cultural_data.sensitivity_score,
                        "stereotype_flags": cultural_data.stereotype_flags,
                        "regional_considerations": cultural_data.regional_considerations
                    },
                    "confidence": (cultural_data.cultural_accuracy_score + cultural_data.sensitivity_score) / 2,
                    "time_spent": 8,
                    "notes": f"Cultural context: {cultural_data.cultural_context}"
                }
            }
        }
    }
    
    annotation = await create_llm_annotation(annotation_data)
    return {"message": "Cultural appropriateness review submitted", "annotation": annotation}


@router.post("/creative-evaluation")
async def submit_creative_evaluation(
    task_id: str,
    creative_data: CreativeContentEvaluation,
    current_user: User = Depends(get_current_user)
):
    """Submit creative content evaluation"""
    if not any(role in ["annotator", "validator", "admin"] for role in current_user.role):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions for creative evaluation tasks"
        )
    
    # Calculate overall creative score
    scores = [
        creative_data.originality_score,
        creative_data.coherence_score,
        creative_data.engagement_score,
        creative_data.style_appropriateness_score
    ]
    if creative_data.technical_quality_score:
        scores.append(creative_data.technical_quality_score)
    
    overall_creative_score = sum(scores) / len(scores)
    
    annotation_data = {
        "task_id": task_id,
        "user_id": current_user.id,
        "annotation_type": AnnotationType.CREATIVE_CONTENT_EVALUATION,
        "data": {
            "annotation_results": {
                "creative_evaluation": {
                    "result": {
                        "originality": creative_data.originality_score,
                        "coherence": creative_data.coherence_score,
                        "engagement": creative_data.engagement_score,
                        "style_appropriateness": creative_data.style_appropriateness_score,
                        "technical_quality": creative_data.technical_quality_score,
                        "emotional_impact": creative_data.emotional_impact_rating,
                        "overall_score": overall_creative_score
                    },
                    "confidence": overall_creative_score * 20,  # Convert to percentage
                    "time_spent": 15,
                    "notes": "Creative content evaluation with artistic assessment"
                }
            }
        }
    }
    
    annotation = await create_llm_annotation(annotation_data)
    return {"message": "Creative evaluation submitted", "annotation": annotation}


@router.post("/prompt-assessment")
async def submit_prompt_assessment(
    task_id: str,
    prompt_data: PromptQualityAssessment,
    current_user: User = Depends(get_current_user)
):
    """Submit prompt quality assessment"""
    if not any(role in ["annotator", "validator", "admin"] for role in current_user.role):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions for prompt assessment tasks"
        )
    
    # Calculate overall prompt quality score
    overall_score = (
        prompt_data.clarity_score + 
        prompt_data.specificity_score + 
        prompt_data.appropriateness_score + 
        prompt_data.completeness_score
    ) / 4
    
    annotation_data = {
        "task_id": task_id,
        "user_id": current_user.id,
        "annotation_type": AnnotationType.PROMPT_QUALITY_ASSESSMENT,
        "data": {
            "annotation_results": {
                "prompt_assessment": {
                    "result": {
                        "clarity": prompt_data.clarity_score,
                        "specificity": prompt_data.specificity_score,
                        "appropriateness": prompt_data.appropriateness_score,
                        "completeness": prompt_data.completeness_score,
                        "overall_score": overall_score,
                        "improvement_suggestions": prompt_data.suggested_improvements,
                        "improved_example": prompt_data.improved_prompt_example
                    },
                    "confidence": overall_score * 20,  # Convert to percentage
                    "time_spent": 7,
                    "notes": f"Assessed prompt quality across 4 dimensions"
                }
            }
        }
    }
    
    annotation = await create_llm_annotation(annotation_data)
    return {"message": "Prompt quality assessment submitted", "annotation": annotation}


@router.get("/tasks")
async def get_llm_tasks(
    current_user: User = Depends(get_current_user),
    task_type: Optional[str] = Query(None),
    priority: Optional[str] = Query("high")
):
    """Get available LLM annotation tasks"""
    if not any(role in ["annotator", "validator", "admin"] for role in current_user.role):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions for LLM tasks"
        )
    
    # Filter LLM-specific tasks
    llm_task_types = [
        "response_ranking", "response_quality_scoring", "instruction_following",
        "conversation_quality", "safety_harm_detection", "cultural_appropriateness",
        "creative_content_evaluation", "prompt_quality_assessment"
    ]
    
    tasks = await get_filtered_llm_tasks(
        user_id=current_user.id,
        task_types=llm_task_types if not task_type else [task_type],
        priority=priority
    )
    
    return {"tasks": tasks, "count": len(tasks)}


@router.get("/leaderboard")
async def get_llm_leaderboard(
    current_user: User = Depends(get_current_user),
    time_period: str = Query("monthly")
):
    """Get LLM annotation leaderboard"""
    if not any(role in ["validator", "admin"] for role in current_user.role):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only validators and admins can view leaderboards"
        )
    
    leaderboard = await get_llm_annotation_leaderboard(time_period)
    return {"leaderboard": leaderboard, "period": time_period}


# Helper functions (would be implemented in service layer)
async def create_llm_annotation(annotation_data: Dict[str, Any]):
    """Create LLM annotation with specialized validation"""
    # Add LLM-specific validation logic here
    return {"id": "llm_ann_123", "status": "submitted"}

async def get_filtered_llm_tasks(user_id: str, task_types: List[str], priority: str):
    """Get LLM tasks filtered by type and priority"""
    return []  # Placeholder - would implement actual task filtering

async def get_llm_annotation_leaderboard(time_period: str):
    """Get performance leaderboard for LLM annotators"""
    return []  # Placeholder - would implement leaderboard logic
