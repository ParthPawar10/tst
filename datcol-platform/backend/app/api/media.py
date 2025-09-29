from fastapi import APIRouter, Depends, HTTPException, status, File, UploadFile, Query
from fastapi.responses import FileResponse
from typing import List, Optional, Dict, Any
import os
import shutil
from ..core.security import get_current_user
from ..schemas.user import User
from ..schemas.media import MediaFile, FileVersion, MediaProcessingJob
from ..schemas.project import Project

router = APIRouter()


@router.post("/upload")
async def upload_file(
    file: UploadFile = File(...),
    project_id: str = Query(...),
    current_user: User = Depends(get_current_user)
):
    """Upload a media file to a project"""
    # Verify user has access to project
    if not await verify_project_access(project_id, current_user):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No access to this project"
        )
    
    # Check file type and size
    if not await validate_file_upload(file):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid file type or size"
        )
    
    # Save file and create database record
    media_file = await save_uploaded_file(file, project_id, current_user.id)
    
    # Start processing job for certain file types
    if await requires_processing(file.content_type):
        processing_job = await start_media_processing(media_file["id"])
        return {
            "media_file": media_file,
            "processing_job": processing_job,
            "message": "File uploaded and processing started"
        }
    
    return {"media_file": media_file, "message": "File uploaded successfully"}


@router.post("/batch-upload")
async def batch_upload_files(
    files: List[UploadFile] = File(...),
    project_id: str = Query(...),
    current_user: User = Depends(get_current_user)
):
    """Upload multiple files to a project"""
    if not await verify_project_access(project_id, current_user):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No access to this project"
        )
    
    upload_results = []
    for file in files:
        try:
            if await validate_file_upload(file):
                media_file = await save_uploaded_file(file, project_id, current_user.id)
                upload_results.append({"file": file.filename, "status": "success", "media_file": media_file})
            else:
                upload_results.append({"file": file.filename, "status": "failed", "error": "Invalid file"})
        except Exception as e:
            upload_results.append({"file": file.filename, "status": "failed", "error": str(e)})
    
    return {"batch_upload": upload_results, "total": len(files)}


@router.get("/")
async def list_media_files(
    current_user: User = Depends(get_current_user),
    project_id: Optional[str] = Query(None),
    file_type: Optional[str] = Query(None),
    skip: int = Query(0),
    limit: int = Query(50)
):
    """List media files accessible to user"""
    media_files = await get_user_media_files(current_user, project_id, file_type, skip, limit)
    return {"media_files": media_files, "total": len(media_files)}


@router.get("/{file_id}")
async def get_media_file(
    file_id: str,
    current_user: User = Depends(get_current_user)
):
    """Get media file details"""
    media_file = await get_media_file_if_accessible(file_id, current_user)
    return {"media_file": media_file}


@router.delete("/{file_id}")
async def delete_media_file(
    file_id: str,
    current_user: User = Depends(get_current_user)
):
    """Delete a media file (Admin or file owner only)"""
    if not await verify_file_delete_access(file_id, current_user):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cannot delete this file"
        )
    
    await delete_file_and_versions(file_id)
    return {"message": "File deleted successfully"}


@router.get("/{file_id}/download")
async def download_media_file(
    file_id: str,
    version: Optional[str] = Query(None),
    current_user: User = Depends(get_current_user)
):
    """Download a media file"""
    if not await verify_file_access(file_id, current_user):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No access to this file"
        )
    
    file_path = await get_file_download_path(file_id, version)
    if not os.path.exists(file_path):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found"
        )
    
    # Log download activity
    await log_file_download(file_id, current_user.id)
    
    return FileResponse(
        path=file_path,
        filename=os.path.basename(file_path),
        media_type='application/octet-stream'
    )


@router.post("/{file_id}/process")
async def process_media_file(
    file_id: str,
    processing_options: Dict[str, Any],
    current_user: User = Depends(get_current_user)
):
    """Start file processing job (Admin only)"""
    if "admin" not in current_user.role:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    
    processing_job = await start_media_processing(file_id, processing_options)
    return {"processing_job": processing_job, "message": "Processing started"}


# Helper functions (would be implemented in service layer)
async def verify_project_access(project_id, user):
    """Verify user has access to project"""
    return True  # Placeholder

async def verify_file_access(file_id, user):
    """Verify user has access to file"""
    return True  # Placeholder

async def verify_file_delete_access(file_id, user):
    """Verify user can delete the file"""
    return True  # Placeholder

async def validate_file_upload(file):
    """Validate uploaded file"""
    return True  # Placeholder

async def save_uploaded_file(file, project_id, user_id):
    """Save uploaded file to storage and database"""
    return {"id": "file_123", "filename": file.filename}  # Placeholder

async def requires_processing(content_type):
    """Check if file type requires processing"""
    return content_type and content_type.startswith(("image/", "video/", "audio/"))  # Placeholder

async def start_media_processing(file_id, options=None):
    """Start media processing job"""
    return {"job_id": "job_123", "status": "started"}  # Placeholder

async def get_user_media_files(user, project_id, file_type, skip, limit):
    """Get media files accessible to user"""
    return []  # Placeholder

async def get_media_file_if_accessible(file_id, user):
    """Get media file if user has access"""
    return {"id": file_id, "filename": "sample.jpg"}  # Placeholder

async def get_file_download_path(file_id, version):
    """Get file path for download"""
    return f"/tmp/files/{file_id}"  # Placeholder

async def log_file_download(file_id, user_id):
    """Log file download activity"""
    pass  # Placeholder

async def delete_file_and_versions(file_id):
    """Delete file and all versions"""
    pass  # Placeholder
