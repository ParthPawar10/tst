"""
Task Assignment Service
Handles task assignment logic, freelance vs bound tasks, and assignment management
"""

from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from bson import ObjectId

from ..schemas.task import Task, TaskAssignment, TaskStatus, TaskType, TaskPriority
from ..schemas.user import User
from ..schemas.project import Project


class AssignmentType:
    FREELANCE = "freelance"  # Annotator can accept/reject
    BOUND = "bound"  # Annotator must complete


class TaskAssignmentService:
    
    @staticmethod
    async def assign_task_to_user(
        task_id: str,
        user_id: str,
        assigned_by: str,
        assignment_type: str = AssignmentType.FREELANCE,
        deadline: Optional[datetime] = None
    ) -> TaskAssignment:
        """Assign a task to a specific user"""
        
        # Get the task
        task = await Task.get(task_id)
        if not task:
            raise ValueError(f"Task {task_id} not found")
        
        # Check if task is already assigned
        existing_assignment = await TaskAssignment.find_one(
            TaskAssignment.task_id == task_id,
            TaskAssignment.status.nin([TaskStatus.REJECTED, TaskStatus.EXPIRED])
        )
        if existing_assignment:
            raise ValueError(f"Task {task_id} is already assigned")
        
        # Create assignment
        assignment = TaskAssignment(
            task_id=task_id,
            user_id=user_id,
            project_id=task.project_id,
            assigned_by=assigned_by,
            assignment_type=assignment_type,
            deadline=deadline
        )
        
        # Update task status
        task.assigned_to = user_id
        task.assigned_at = datetime.utcnow()
        task.status = TaskStatus.ASSIGNED
        
        # Save both
        await assignment.insert()
        await task.save()
        
        return assignment
    
    @staticmethod
    async def get_user_assignments(
        user_id: str,
        status_filter: Optional[TaskStatus] = None,
        assignment_type: Optional[str] = None,
        project_id: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Get all assignments for a user with task details"""
        
        # Build query
        query = {"user_id": user_id}
        if status_filter:
            query["status"] = status_filter
        if assignment_type:
            query["assignment_type"] = assignment_type
        if project_id:
            query["project_id"] = project_id
        
        assignments = await TaskAssignment.find(query).to_list()
        
        # Enrich with task and project details
        enriched_assignments = []
        for assignment in assignments:
            # Get task details
            task = await Task.get(assignment.task_id)
            if not task:
                continue
                
            # Get project details
            project = await Project.get(assignment.project_id)
            
            assignment_dict = assignment.dict()
            assignment_dict["task"] = task.dict()
            assignment_dict["project"] = project.dict() if project else None
            
            enriched_assignments.append(assignment_dict)
        
        return enriched_assignments
    
    @staticmethod
    async def accept_assignment(assignment_id: str, user_id: str) -> bool:
        """Accept a freelance assignment"""
        
        assignment = await TaskAssignment.get(assignment_id)
        if not assignment:
            raise ValueError("Assignment not found")
        
        if assignment.user_id != user_id:
            raise ValueError("Assignment does not belong to this user")
        
        if assignment.assignment_type != AssignmentType.FREELANCE:
            raise ValueError("Only freelance assignments can be accepted")
        
        if assignment.status != TaskStatus.ASSIGNED:
            raise ValueError("Assignment is not in assigned status")
        
        # Update assignment
        assignment.status = TaskStatus.ASSIGNED
        assignment.accepted_at = datetime.utcnow()
        await assignment.save()
        
        return True
    
    @staticmethod
    async def reject_assignment(assignment_id: str, user_id: str, reason: Optional[str] = None) -> bool:
        """Reject a freelance assignment"""
        
        assignment = await TaskAssignment.get(assignment_id)
        if not assignment:
            raise ValueError("Assignment not found")
        
        if assignment.user_id != user_id:
            raise ValueError("Assignment does not belong to this user")
        
        if assignment.assignment_type != AssignmentType.FREELANCE:
            raise ValueError("Only freelance assignments can be rejected")
        
        # Update assignment
        assignment.status = TaskStatus.REJECTED
        assignment.user_notes = reason
        await assignment.save()
        
        # Update task to be unassigned
        task = await Task.get(assignment.task_id)
        if task:
            task.assigned_to = None
            task.assigned_at = None
            task.status = TaskStatus.CREATED
            await task.save()
        
        return True
    
    @staticmethod
    async def start_task(assignment_id: str, user_id: str) -> bool:
        """Start working on a task"""
        
        assignment = await TaskAssignment.get(assignment_id)
        if not assignment:
            raise ValueError("Assignment not found")
        
        if assignment.user_id != user_id:
            raise ValueError("Assignment does not belong to this user")
        
        if assignment.status not in [TaskStatus.ASSIGNED]:
            raise ValueError("Assignment cannot be started")
        
        # Update assignment
        assignment.status = TaskStatus.IN_PROGRESS
        assignment.started_at = datetime.utcnow()
        assignment.last_activity = datetime.utcnow()
        await assignment.save()
        
        # Update task
        task = await Task.get(assignment.task_id)
        if task:
            task.status = TaskStatus.IN_PROGRESS
            task.started_at = datetime.utcnow()
            task.attempt_count += 1
            await task.save()
        
        return True
    
    @staticmethod
    async def submit_task(
        assignment_id: str,
        user_id: str,
        submission_data: Dict[str, Any],
        confidence_score: Optional[float] = None
    ) -> bool:
        """Submit a completed task"""
        
        assignment = await TaskAssignment.get(assignment_id)
        if not assignment:
            raise ValueError("Assignment not found")
        
        if assignment.user_id != user_id:
            raise ValueError("Assignment does not belong to this user")
        
        if assignment.status != TaskStatus.IN_PROGRESS:
            raise ValueError("Assignment is not in progress")
        
        # Calculate completion time
        completion_time = None
        if assignment.started_at:
            completion_time = int((datetime.utcnow() - assignment.started_at).total_seconds() / 60)
        
        # Update assignment
        assignment.status = TaskStatus.SUBMITTED
        assignment.submitted_at = datetime.utcnow()
        assignment.submission_data = submission_data
        assignment.completion_time = completion_time
        assignment.confidence_score = confidence_score
        await assignment.save()
        
        # Update task
        task = await Task.get(assignment.task_id)
        if task:
            task.status = TaskStatus.SUBMITTED
            task.submitted_at = datetime.utcnow()
            task.actual_time_spent = completion_time
            task.progress_percentage = 100.0
            await task.save()
        
        return True
    
    @staticmethod
    async def get_tasks_by_type(
        user_id: str,
        task_type_category: str,  # "text", "image", "audio", "video"
        status_filter: Optional[TaskStatus] = None
    ) -> List[Dict[str, Any]]:
        """Get tasks grouped by type category for dashboard view"""
        
        # Map categories to task types
        type_mapping = {
            "text": [
                TaskType.TEXT_ANNOTATION, TaskType.TEXT_TRANSLATION,
                TaskType.TEXT_TRANSLITERATION, TaskType.TEXT_TRANSCRIPTION,
                TaskType.TEXT_SENTIMENT_ANALYSIS, TaskType.TEXT_ENTITY_EXTRACTION,
                TaskType.TEXT_CLASSIFICATION, TaskType.TEXT_GRAMMAR_CORRECTION,
                TaskType.TEXT_SUMMARIZATION, TaskType.TEXT_KEYWORD_EXTRACTION,
                TaskType.TEXT_LANGUAGE_DETECTION
            ],
            "image": [
                TaskType.IMAGE_ANNOTATION, TaskType.IMAGE_OBJECT_DETECTION,
                TaskType.IMAGE_CLASSIFICATION, TaskType.IMAGE_CAPTIONING,
                TaskType.IMAGE_OCR_EXTRACTION, TaskType.IMAGE_FACIAL_RECOGNITION,
                TaskType.IMAGE_SCENE_DESCRIPTION, TaskType.IMAGE_COLOR_ANALYSIS,
                TaskType.IMAGE_QUALITY_ASSESSMENT, TaskType.IMAGE_CONTENT_MODERATION
            ],
            "audio": [
                TaskType.AUDIO_ANNOTATION, TaskType.AUDIO_SPEECH_TRANSCRIPTION,
                TaskType.AUDIO_SPEAKER_IDENTIFICATION, TaskType.AUDIO_LANGUAGE_DETECTION,
                TaskType.AUDIO_TRANSLATION, TaskType.AUDIO_EMOTION_RECOGNITION,
                TaskType.AUDIO_QUALITY_RATING, TaskType.AUDIO_NOISE_ASSESSMENT,
                TaskType.AUDIO_MUSIC_TRANSCRIPTION, TaskType.AUDIO_SOUND_CLASSIFICATION
            ],
            "video": [
                TaskType.VIDEO_ANNOTATION, TaskType.VIDEO_TRANSCRIPTION,
                TaskType.VIDEO_ACTION_RECOGNITION, TaskType.VIDEO_OBJECT_TRACKING,
                TaskType.VIDEO_SCENE_SEGMENTATION, TaskType.VIDEO_SUBTITLE_CREATION,
                TaskType.VIDEO_CLASSIFICATION, TaskType.VIDEO_FACE_DETECTION,
                TaskType.VIDEO_MOTION_ANALYSIS, TaskType.VIDEO_SUMMARIZATION
            ]
        }
        
        task_types = type_mapping.get(task_type_category, [])
        if not task_types:
            return []
        
        # Get assignments for this user
        assignments = await TaskAssignmentService.get_user_assignments(
            user_id=user_id,
            status_filter=status_filter
        )
        
        # Filter by task type
        filtered_assignments = [
            assignment for assignment in assignments
            if assignment["task"]["task_type"] in task_types
        ]
        
        return filtered_assignments
    
    @staticmethod
    async def get_available_tasks(
        user_id: str,
        task_type_category: Optional[str] = None,
        limit: int = 50
    ) -> List[Dict[str, Any]]:
        """Get available tasks that can be claimed by the user"""
        
        # Get user to check skills/languages
        user = await User.get(user_id)
        if not user:
            return []
        
        # Find unassigned tasks
        query = {
            "status": TaskStatus.CREATED,
            "assigned_to": None
        }
        
        tasks = await Task.find(query).limit(limit).to_list()
        
        # Filter by task type if specified
        if task_type_category:
            type_mapping = {
                "text": ["text_"],
                "image": ["image_"],
                "audio": ["audio_"],
                "video": ["video_"]
            }
            prefixes = type_mapping.get(task_type_category, [])
            if prefixes:
                tasks = [
                    task for task in tasks
                    if any(task.task_type.startswith(prefix) for prefix in prefixes)
                ]
        
        # Enrich with project details
        enriched_tasks = []
        for task in tasks:
            project = await Project.get(task.project_id)
            task_dict = task.dict()
            task_dict["project"] = project.dict() if project else None
            enriched_tasks.append(task_dict)
        
        return enriched_tasks


class FreelanceTaskService:
    """Service for managing freelance task marketplace"""
    
    @staticmethod
    async def post_task_to_marketplace(
        task_id: str,
        deadline: Optional[datetime] = None,
        reward_amount: Optional[float] = None
    ):
        """Make a task available in the freelance marketplace"""
        
        task = await Task.get(task_id)
        if not task:
            raise ValueError("Task not found")
        
        # Update task for marketplace
        if deadline:
            task.deadline = deadline
        if reward_amount:
            task.reward.base_amount = reward_amount
        
        task.status = TaskStatus.CREATED  # Available for claiming
        await task.save()
        
        return True
    
    @staticmethod
    async def claim_freelance_task(task_id: str, user_id: str) -> TaskAssignment:
        """Claim a task from the freelance marketplace"""
        
        task = await Task.get(task_id)
        if not task:
            raise ValueError("Task not found")
        
        if task.assigned_to:
            raise ValueError("Task is already assigned")
        
        # Create freelance assignment
        assignment = await TaskAssignmentService.assign_task_to_user(
            task_id=task_id,
            user_id=user_id,
            assigned_by="self",  # Self-assigned
            assignment_type=AssignmentType.FREELANCE,
            deadline=task.deadline
        )
        
        return assignment
