from fastapi import APIRouter, Depends, HTTPException, status, Query
from typing import List, Optional
from ..core.security import get_current_user
from ..schemas.user import User, UserRole
from ..schemas.task import Task, TaskStatus, TaskType, TaskAssignment
from ..schemas.project import Project
from ..services.task_assignment import TaskAssignmentService, FreelanceTaskService, AssignmentType
from datetime import datetime

router = APIRouter()


@router.get("/")
async def list_tasks(
    current_user: User = Depends(get_current_user),
    project_id: Optional[str] = Query(None),
    status_filter: Optional[TaskStatus] = Query(None),
    assigned_only: bool = Query(True)
):
    """List tasks available to the current user"""
    if assigned_only:
        tasks = await TaskAssignmentService.get_user_assignments(
            user_id=str(current_user.id),
            status_filter=status_filter,
            project_id=project_id
        )
    else:
        tasks = await TaskAssignmentService.get_available_tasks(
            user_id=str(current_user.id)
        )
    
    return {"tasks": tasks, "total": len(tasks)}


@router.post("/batch-create")
async def create_task_batch(
    batch_data: dict,
    current_user: User = Depends(get_current_user)
):
    """Create a batch of tasks from project data (Admin/Project Owner only)"""
    if not any(role in ["admin"] for role in current_user.role):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admins can create task batches"
        )
    
    # Implementation would create tasks from uploaded data
    return {"message": "Task batch created", "batch_id": "batch_123", "tasks_created": 50}


@router.post("/{task_id}/assign")
async def assign_task(
    task_id: str,
    user_id: str,
    assignment_type: str = "freelance",
    deadline: Optional[str] = None,
    current_user: User = Depends(get_current_user)
):
    """Assign a task to a specific user (Admin only)"""
    if not any(role in ["admin"] for role in current_user.role):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admins can assign tasks"
        )
    
    if assignment_type not in [AssignmentType.FREELANCE, AssignmentType.BOUND]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Assignment type must be 'freelance' or 'bound'"
        )
    
    try:
        deadline_dt = None
        if deadline:
            deadline_dt = datetime.fromisoformat(deadline.replace('Z', '+00:00'))
        
        assignment = await TaskAssignmentService.assign_task_to_user(
            task_id=task_id,
            user_id=user_id,
            assigned_by=str(current_user.id),
            assignment_type=assignment_type,
            deadline=deadline_dt
        )
        
        return {
            "message": f"Task assigned successfully",
            "assignment_id": str(assignment.id),
            "assignment_type": assignment_type,
            "user_id": user_id
        }
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/{task_id}/marketplace")
async def post_to_marketplace(
    task_id: str,
    deadline: Optional[str] = None,
    reward_amount: Optional[float] = None,
    current_user: User = Depends(get_current_user)
):
    """Post a task to the freelance marketplace (Admin only)"""
    if not any(role in ["admin"] for role in current_user.role):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admins can post tasks to marketplace"
        )
    
    try:
        deadline_dt = None
        if deadline:
            deadline_dt = datetime.fromisoformat(deadline.replace('Z', '+00:00'))
        
        await FreelanceTaskService.post_task_to_marketplace(
            task_id=task_id,
            deadline=deadline_dt,
            reward_amount=reward_amount
        )
        
        return {"message": "Task posted to marketplace successfully"}
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/{task_id}")
async def get_task(
    task_id: str,
    current_user: User = Depends(get_current_user)
):
    """Get task details"""
    # Check if user has access to this task
    task = await get_task_if_accessible(task_id, current_user)
    return {"task": task}


@router.post("/{task_id}/claim")
async def claim_task(
    task_id: str,
    current_user: User = Depends(get_current_user)
):
    """Claim/accept a task assignment (Annotators)"""
    if not any(role in ["annotator", "validator"] for role in current_user.role):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only annotators and validators can claim tasks"
        )
    
    try:
        assignment = await FreelanceTaskService.claim_freelance_task(
            task_id=task_id,
            user_id=str(current_user.id)
        )
        return {
            "message": f"Task {task_id} claimed successfully",
            "assignment_id": str(assignment.id),
            "assignment_type": assignment.assignment_type
        }
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/assignments/{assignment_id}/accept")
async def accept_assignment(
    assignment_id: str,
    current_user: User = Depends(get_current_user)
):
    """Accept a freelance assignment"""
    try:
        await TaskAssignmentService.accept_assignment(
            assignment_id=assignment_id,
            user_id=str(current_user.id)
        )
        return {"message": "Assignment accepted successfully"}
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/assignments/{assignment_id}/reject")
async def reject_assignment(
    assignment_id: str,
    reason: Optional[str] = None,
    current_user: User = Depends(get_current_user)
):
    """Reject a freelance assignment"""
    try:
        await TaskAssignmentService.reject_assignment(
            assignment_id=assignment_id,
            user_id=str(current_user.id),
            reason=reason
        )
        return {"message": "Assignment rejected successfully"}
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/assignments/{assignment_id}/start")
async def start_assignment(
    assignment_id: str,
    current_user: User = Depends(get_current_user)
):
    """Start working on an assignment"""
    try:
        await TaskAssignmentService.start_task(
            assignment_id=assignment_id,
            user_id=str(current_user.id)
        )
        return {"message": "Assignment started successfully", "status": "in_progress"}
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/assignments/{assignment_id}/submit")
async def submit_assignment(
    assignment_id: str,
    submission_data: dict,
    confidence_score: Optional[float] = None,
    current_user: User = Depends(get_current_user)
):
    """Submit completed assignment with annotations"""
    try:
        await TaskAssignmentService.submit_task(
            assignment_id=assignment_id,
            user_id=str(current_user.id),
            submission_data=submission_data,
            confidence_score=confidence_score
        )
        return {
            "message": "Assignment submitted successfully",
            "status": "submitted"
        }
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/{task_id}/validate")
async def validate_task(
    task_id: str,
    validation_data: dict,
    current_user: User = Depends(get_current_user)
):
    """Validate a submitted task (Validators only)"""
    if not any(role in ["validator", "admin"] for role in current_user.role):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only validators can validate tasks"
        )
    
    # Save validation results
    return {
        "message": f"Task {task_id} validated",
        "validation_result": validation_data.get("result", "approved")
    }


@router.get("/my-assignments")
async def get_my_assignments(
    current_user: User = Depends(get_current_user),
    status_filter: Optional[TaskStatus] = Query(None),
    task_type: Optional[str] = Query(None, description="Filter by type: text, image, audio, video")
):
    """Get tasks assigned to current user, optionally filtered by type"""
    if task_type:
        assignments = await TaskAssignmentService.get_tasks_by_type(
            user_id=str(current_user.id),
            task_type_category=task_type,
            status_filter=status_filter
        )
    else:
        assignments = await TaskAssignmentService.get_user_assignments(
            user_id=str(current_user.id),
            status_filter=status_filter
        )
    
    return {"assignments": assignments, "total": len(assignments)}


@router.get("/my-assignments/{task_type}")
async def get_assignments_by_type(
    task_type: str,
    current_user: User = Depends(get_current_user),
    status_filter: Optional[TaskStatus] = Query(None)
):
    """Get assignments filtered by task type (text, image, audio, video)"""
    if task_type not in ["text", "image", "audio", "video"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Task type must be one of: text, image, audio, video"
        )
    
    assignments = await TaskAssignmentService.get_tasks_by_type(
        user_id=str(current_user.id),
        task_type_category=task_type,
        status_filter=status_filter
    )
    
    return {"assignments": assignments, "total": len(assignments), "type": task_type}


@router.get("/validation-queue")
async def get_validation_queue(
    current_user: User = Depends(get_current_user),
    project_id: Optional[str] = Query(None)
):
    """Get tasks pending validation (Validators only)"""
    if not any(role in ["validator", "admin"] for role in current_user.role):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only validators can access validation queue"
        )
    
    validation_queue = await get_pending_validations(project_id)
    return {"validation_queue": validation_queue}


# Helper functions (would be implemented in service layer)
async def get_user_tasks(user, project_id, status_filter, assigned_only):
    """Get tasks available to user based on role and assignments"""
    return []  # Placeholder

async def get_task_if_accessible(task_id, user):
    """Get task if user has access to it"""
    return {"id": task_id, "title": "Sample Task"}  # Placeholder

async def get_user_assignments(user_id, status_filter):
    """Get tasks assigned to specific user"""
    return []  # Placeholder

async def get_pending_validations(project_id):
    """Get tasks pending validation"""
    return []  # Placeholder
