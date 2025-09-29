from fastapi import APIRouter, Depends, HTTPException, status, Query, File, UploadFile
from typing import List, Optional, Dict, Any
import logging
from ..core.security import get_current_user
from ..schemas.user import User
from ..schemas.annotation import Annotation, AnnotationType, AnnotationStatus
from ..schemas.task import Task

router = APIRouter()


@router.post("/")
async def create_annotation(
    annotation_data: Dict[str, Any],
    current_user: User = Depends(get_current_user)
):
    """Create a new annotation"""
    api_logger = logging.getLogger("datcol-api")
    
    task_id = annotation_data.get("task_id")
    annotation_type = annotation_data.get("annotation_type", "unknown")
    
    api_logger.info(f"ANNOTATION CREATE: User {current_user.username} creating {annotation_type} annotation for task {task_id}")
    
    # Verify user has access to the task
    if not await verify_task_access(task_id, current_user):
        api_logger.warning(f"ANNOTATION ACCESS DENIED: User {current_user.username} denied access to task {task_id}")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No access to this task"
        )
    
    # Create annotation
    annotation = await create_user_annotation(annotation_data, current_user.id)
    
    api_logger.info(f"ANNOTATION SUCCESS: User {current_user.username} created annotation {annotation.get('annotation_id', 'unknown')} for task {task_id}")
    
    return {"annotation": annotation, "message": "Annotation created successfully"}


@router.get("/task/{task_id}")
async def get_task_annotations(
    task_id: str,
    current_user: User = Depends(get_current_user),
    include_history: bool = Query(False)
):
    """Get all annotations for a task"""
    if not await verify_task_access(task_id, current_user):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No access to this task"
        )
    
    annotations = await get_annotations_by_task(task_id, include_history)
    return {"annotations": annotations, "task_id": task_id}


@router.get("/{annotation_id}")
async def get_annotation(
    annotation_id: str,
    current_user: User = Depends(get_current_user)
):
    """Get specific annotation"""
    annotation = await get_annotation_if_accessible(annotation_id, current_user)
    return {"annotation": annotation}


@router.put("/{annotation_id}")
async def update_annotation(
    annotation_id: str,
    update_data: Dict[str, Any],
    current_user: User = Depends(get_current_user)
):
    """Update annotation (only by creator or admin)"""
    annotation = await get_annotation_if_accessible(annotation_id, current_user)
    
    # Check ownership or admin rights
    if annotation["created_by"] != current_user.id and "admin" not in current_user.role:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Can only update your own annotations"
        )
    
    updated_annotation = await update_user_annotation(annotation_id, update_data, current_user.id)
    return {"annotation": updated_annotation, "message": "Annotation updated"}


@router.delete("/{annotation_id}")
async def delete_annotation(
    annotation_id: str,
    current_user: User = Depends(get_current_user)
):
    """Delete annotation (admin only)"""
    if "admin" not in current_user.role:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admins can delete annotations"
        )
    
    await delete_user_annotation(annotation_id)
    return {"message": "Annotation deleted"}


@router.post("/{annotation_id}/validate")
async def validate_annotation(
    annotation_id: str,
    validation_data: Dict[str, Any],
    current_user: User = Depends(get_current_user)
):
    """Validate an annotation (Validators only)"""
    if not any(role in ["validator", "admin"] for role in current_user.role):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only validators can validate annotations"
        )
    
    validation_result = await create_annotation_validation(
        annotation_id, validation_data, current_user.id
    )
    return {"validation": validation_result, "message": "Annotation validated"}


@router.get("/{annotation_id}/history")
async def get_annotation_history(
    annotation_id: str,
    current_user: User = Depends(get_current_user)
):
    """Get annotation edit history"""
    if not await verify_annotation_access(annotation_id, current_user):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No access to this annotation"
        )
    
    history = await get_annotation_edit_history(annotation_id)
    return {"history": history, "annotation_id": annotation_id}


@router.post("/batch-export")
async def export_annotations(
    export_request: Dict[str, Any],
    current_user: User = Depends(get_current_user)
):
    """Export annotations in various formats (Admin/Project Owner)"""
    if not any(role in ["admin"] for role in current_user.role):
        project_id = export_request.get("project_id")
        if not await verify_project_ownership(project_id, current_user.id):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only admins or project owners can export annotations"
            )
    
    export_result = await export_project_annotations(export_request)
    return {"export": export_result, "download_url": f"/api/v1/media/download/{export_result['file_id']}"}


@router.post("/import")
async def import_annotations(
    file: UploadFile = File(...),
    project_id: str = Query(...),
    format_type: str = Query("json"),
    current_user: User = Depends(get_current_user)
):
    """Import annotations from file (Admin only)"""
    if "admin" not in current_user.role:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admins can import annotations"
        )
    
    import_result = await import_annotation_file(file, project_id, format_type)
    return {"import": import_result, "message": f"Imported {import_result['count']} annotations"}


@router.get("/consensus/{task_id}")
async def get_consensus_annotation(
    task_id: str,
    current_user: User = Depends(get_current_user)
):
    """Get consensus annotation for a task"""
    if not await verify_task_access(task_id, current_user):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No access to this task"
        )
    
    consensus = await get_task_consensus(task_id)
    return {"consensus": consensus, "task_id": task_id}


@router.post("/consensus/{task_id}")
async def create_consensus_annotation(
    task_id: str,
    consensus_data: Dict[str, Any],
    current_user: User = Depends(get_current_user)
):
    """Create consensus annotation (Validators/Admin only)"""
    if not any(role in ["validator", "admin"] for role in current_user.role):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only validators can create consensus annotations"
        )
    
    consensus = await create_task_consensus(task_id, consensus_data, current_user.id)
    return {"consensus": consensus, "message": "Consensus annotation created"}


# Helper functions (would be implemented in service layer)
async def verify_task_access(task_id, user):
    """Verify user has access to task"""
    return True  # Placeholder

async def verify_annotation_access(annotation_id, user):
    """Verify user has access to annotation"""
    return True  # Placeholder

async def verify_project_ownership(project_id, user_id):
    """Verify user owns the project"""
    return True  # Placeholder

async def create_user_annotation(annotation_data, user_id):
    """Create annotation in database"""
    return {"id": "ann_123", "created_by": user_id}  # Placeholder

async def get_annotations_by_task(task_id, include_history):
    """Get all annotations for a task"""
    return []  # Placeholder

async def get_annotation_if_accessible(annotation_id, user):
    """Get annotation if user has access"""
    return {"id": annotation_id, "created_by": user.id}  # Placeholder

async def update_user_annotation(annotation_id, update_data, user_id):
    """Update annotation in database"""
    return {"id": annotation_id, "updated_by": user_id}  # Placeholder

async def delete_user_annotation(annotation_id):
    """Delete annotation from database"""
    pass  # Placeholder

async def create_annotation_validation(annotation_id, validation_data, validator_id):
    """Create validation record"""
    return {"id": "val_123", "validator": validator_id}  # Placeholder

async def get_annotation_edit_history(annotation_id):
    """Get annotation edit history"""
    return []  # Placeholder

async def export_project_annotations(export_request):
    """Export annotations to file"""
    return {"file_id": "export_123", "format": "json"}  # Placeholder

async def import_annotation_file(file, project_id, format_type):
    """Import annotations from file"""
    return {"count": 100, "success": True}  # Placeholder

async def get_task_consensus(task_id):
    """Get consensus annotation for task"""
    return {"id": "consensus_123"}  # Placeholder

async def create_task_consensus(task_id, consensus_data, user_id):
    """Create consensus annotation"""
    return {"id": "consensus_123", "created_by": user_id}  # Placeholder
