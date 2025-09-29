from fastapi import APIRouter, Depends, HTTPException, status, Query, File, UploadFile
from typing import List, Optional, Dict, Any
from ..core.security import get_current_user
from ..schemas.user import User
from ..schemas.project import Project, ProjectStatus
from ..services.project_service import ProjectService

router = APIRouter()


@router.post("/", response_model=dict, status_code=status.HTTP_201_CREATED)
async def create_project(
    project_data: dict,
    current_user: User = Depends(get_current_user)
):
    """Create a new project with annotation requirements and team setup"""
    # Check if user has admin or project creator role
    if not any(role in ["admin", "annotator"] for role in current_user.role):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions to create projects"
        )
    
    project_service = ProjectService()
    project = await project_service.create_project(current_user.id, project_data)
    return {"message": "Project created successfully", "project": project}


@router.post("/{project_id}/requirements")
async def set_annotation_requirements(
    project_id: str,
    requirements_data: dict,
    current_user: User = Depends(get_current_user)
):
    """Set detailed annotation requirements for the project"""
    project_service = ProjectService()
    project = await project_service.get_project(project_id, current_user.id)
    
    if not project or project["owner_id"] != str(current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only project owner can set requirements"
        )
    
    updated_project = await project_service.set_annotation_requirements(
        project_id, requirements_data
    )
    return {"message": "Annotation requirements updated", "requirements": updated_project}


@router.post("/{project_id}/assign-annotators")
async def assign_annotators(
    project_id: str,
    assignment_data: dict,  # {"annotator_ids": [], "validator_ids": [], "criteria": {}}
    current_user: User = Depends(get_current_user)
):
    """Assign annotators and validators to the project"""
    project_service = ProjectService()
    
    # Verify project ownership or admin access
    project = await project_service.get_project(project_id, current_user.id)
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )
    
    # Allow access if user is project owner or admin
    if project["owner_id"] != str(current_user.id) and "admin" not in current_user.role:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only project owner or admin can assign team members"
        )
    
    assignment_result = await project_service.assign_team_members(
        project_id, assignment_data
    )
    return {"message": "Team members assigned successfully", "assignment": assignment_result}


@router.get("/available-annotators")
async def get_available_annotators_global(
    skills: List[str] = Query([]),
    current_user: User = Depends(get_current_user)
):
    """Get available annotators with specific skills (Admin only)"""
    if "admin" not in current_user.role:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    
    annotators = await get_available_annotators_for_skills(skills)
    return {"annotators": annotators, "total": len(annotators)}


@router.get("/{project_id}/available-annotators")
async def get_available_annotators(
    project_id: str,
    current_user: User = Depends(get_current_user),
    skills_filter: Optional[str] = Query(None),
    language_filter: Optional[str] = Query(None)
):
    """Get list of available annotators for the project based on skills and criteria"""
    from ..services.user_service import UserService
    
    user_service = UserService()
    available_annotators = await user_service.get_available_annotators(
        project_id, skills_filter, language_filter
    )
    return {"annotators": available_annotators}


@router.get("/", response_model=List[dict])
async def list_projects(
    current_user: User = Depends(get_current_user),
    status: Optional[ProjectStatus] = Query(None),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0)
):
    """List user's projects"""
    project_service = ProjectService()
    projects = await project_service.get_user_projects(
        current_user.id, status, limit, offset
    )
    return projects


@router.get("/{project_id}")
async def get_project(
    project_id: str,
    current_user: User = Depends(get_current_user)
):
    """Get project details"""
    project_service = ProjectService()
    project = await project_service.get_project(project_id, current_user.id)
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )
    return project


@router.put("/{project_id}")
async def update_project(
    project_id: str,
    project_data: dict,
    current_user: User = Depends(get_current_user)
):
    """Update project information"""
    project_service = ProjectService()
    project = await project_service.update_project(project_id, current_user.id, project_data)
    return {"message": "Project updated successfully", "project": project}


@router.delete("/{project_id}")
async def delete_project(
    project_id: str,
    current_user: User = Depends(get_current_user)
):
    """Delete a project"""
    project_service = ProjectService()
    await project_service.delete_project(project_id, current_user.id)
    return {"message": "Project deleted successfully"}


@router.post("/{project_id}/data")
async def upload_project_data(
    project_id: str,
    files: List[UploadFile] = File(...),
    current_user: User = Depends(get_current_user)
):
    """Upload data files to project"""
    project_service = ProjectService()
    uploaded_files = await project_service.upload_data_files(
        project_id, current_user.id, files
    )
    return {
        "message": f"Successfully uploaded {len(uploaded_files)} files",
        "files": uploaded_files
    }


@router.get("/{project_id}/data")
async def list_project_data(
    project_id: str,
    current_user: User = Depends(get_current_user),
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0)
):
    """List project data samples"""
    project_service = ProjectService()
    data_samples = await project_service.get_project_data(
        project_id, current_user.id, limit, offset
    )
    return data_samples


@router.get("/{project_id}/stats")
async def get_project_stats(
    project_id: str,
    current_user: User = Depends(get_current_user)
):
    """Get project statistics"""
    project_service = ProjectService()
    stats = await project_service.get_project_stats(project_id, current_user.id)
    return stats


@router.post("/{project_id}/invite")
async def invite_collaborator(
    project_id: str,
    invitation_data: dict,
    current_user: User = Depends(get_current_user)
):
    """Invite collaborator to project"""
    project_service = ProjectService()
    invitation = await project_service.invite_collaborator(
        project_id, current_user.id, invitation_data
    )
    return {"message": "Invitation sent successfully", "invitation": invitation}


@router.get("/{project_id}/team")
async def get_project_team(
    project_id: str,
    current_user: User = Depends(get_current_user)
):
    """Get project team members"""
    project_service = ProjectService()
    team = await project_service.get_project_team(project_id, current_user.id)
    return team


@router.post("/{project_id}/export")
async def export_project_data(
    project_id: str,
    export_options: dict,
    current_user: User = Depends(get_current_user)
):
    """Export project data and annotations"""
    project_service = ProjectService()
    export_result = await project_service.export_project_data(
        project_id, current_user.id, export_options
    )
    return export_result


# Helper functions (would be implemented in service layer)
async def verify_project_access(project_id, user):
    """Verify user has access to project"""
    return True  # Placeholder

async def verify_project_ownership(project_id, user_id):
    """Verify user owns the project"""
    return True  # Placeholder

async def get_available_annotators_for_skills(skills):
    """Get annotators available for specific skills"""
    # Return mock data for testing
    return [
        {
            "id": "user_456",
            "username": "annotator1", 
            "skills": ["audio", "transcription"],
            "rating": 4.8,
            "availability": "available"
        },
        {
            "id": "user_789",
            "username": "annotator2",
            "skills": ["audio", "sentiment", "speaker_identification"], 
            "rating": 4.6,
            "availability": "available"
        }
    ]

async def assign_annotators_to_project(project_id, assignment_data, admin_id):
    """Assign annotators to a project"""
    return {
        "assigned_users": assignment_data.get("annotator_ids", []),
        "assignment_type": assignment_data.get("assignment_type", "primary"),
        "max_tasks_per_annotator": assignment_data.get("max_tasks_per_annotator", 50)
    }
