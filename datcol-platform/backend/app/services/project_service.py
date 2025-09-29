from typing import List, Optional, Dict, Any
from fastapi import UploadFile
from ..schemas.project import Project, DataSample, ProjectStats
from ..schemas.media import MediaFile
from ..schemas.user import User
import uuid
import os
import logging


class ProjectService:
    """Service class for project-related operations"""
    
    async def create_project(self, user_id: str, project_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new project"""
        # Handle both old and new project creation formats
        data_type = project_data.get("data_type", project_data.get("project_type", "text"))
        
        # Process annotation requirements
        annotation_requirements = []
        req_data = project_data.get("annotation_requirements")
        
        if isinstance(req_data, dict):
            # New format - convert dict to list of AnnotationRequirement objects
            annotation_types = req_data.get("annotation_types", [])
            for ann_type in annotation_types:
                from ..schemas.project import AnnotationRequirement
                annotation_requirements.append(AnnotationRequirement(
                    type=ann_type,
                    required=True,
                    instructions=req_data.get("instructions", "")
                ))
        elif isinstance(req_data, list):
            # Old format - already a list
            from ..schemas.project import AnnotationRequirement
            for req in req_data:
                if isinstance(req, dict):
                    annotation_requirements.append(AnnotationRequirement(**req))
                else:
                    annotation_requirements.append(req)
        
        # Process quality control settings
        quality_control_data = project_data.get("quality_control", {})
        if isinstance(quality_control_data, dict):
            from ..schemas.project import QualityControl
            quality_control = QualityControl(**quality_control_data)
        else:
            quality_control = quality_control_data
        
        project = Project(
            name=project_data["name"],
            description=project_data.get("description"),
            owner_id=str(user_id),
            data_type=data_type,
            source_language=project_data.get("source_language"),
            target_languages=project_data.get("target_languages", []),
            annotation_requirements=annotation_requirements,
            instructions=project_data.get("instructions"),
            quality_control=quality_control,
            visibility=project_data.get("visibility", "private"),
            tags=project_data.get("tags", []),
            category=project_data.get("category")
        )
        
        await project.insert()
        
        # Create initial project stats
        stats = ProjectStats(project_id=str(project.id))
        await stats.insert()
        
        return project.dict()
    
    async def get_user_projects(
        self, 
        user_id: str, 
        status_filter: Optional[str] = None,
        limit: int = 20, 
        offset: int = 0
    ) -> List[Dict[str, Any]]:
        """Get projects for a user"""
        query = {"owner_id": str(user_id)}
        if status_filter:
            query["status"] = status_filter
            
        projects = await Project.find(query).skip(offset).limit(limit).to_list()
        return [project.dict() for project in projects]
    
    async def get_project(self, project_id: str, user_id: str) -> Optional[Dict[str, Any]]:
        """Get project details"""
        from bson import ObjectId
        
        # First try to get by ObjectId
        try:
            project = await Project.get(ObjectId(project_id))
            if project:
                # Check if user has access
                if (project.owner_id == str(user_id) or 
                    str(user_id) in project.team_members or 
                    project.visibility == "public"):
                    return project.dict()
            return None
        except Exception:
            return None
    
    async def update_project(
        self, 
        project_id: str, 
        user_id: str, 
        project_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Update project information"""
        project = await Project.find_one({
            "id": project_id,
            "owner_id": str(user_id)
        })
        
        if not project:
            return None
        
        # Update allowed fields
        allowed_fields = [
            'name', 'description', 'instructions', 'target_languages',
            'annotation_requirements', 'quality_control', 'tags', 'status'
        ]
        
        for field in allowed_fields:
            if field in project_data:
                setattr(project, field, project_data[field])
        
        await project.save()
        return project.dict()
    
    async def delete_project(self, project_id: str, user_id: str) -> bool:
        """Delete a project"""
        project = await Project.find_one({
            "id": project_id,
            "owner_id": str(user_id)
        })
        
        if project:
            await project.delete()
            return True
        return False
    
    async def upload_data_files(
        self, 
        project_id: str, 
        user_id: str, 
        files: List[UploadFile]
    ) -> List[Dict[str, Any]]:
        """Upload data files to project"""
        upload_logger = logging.getLogger("datcol-uploads")
        
        upload_logger.info(f"UPLOAD START: User {user_id} uploading {len(files)} files to project {project_id}")
        
        project = await self.get_project(project_id, user_id)
        if not project:
            upload_logger.error(f"UPLOAD ERROR: Project {project_id} not found or access denied for user {user_id}")
            return []
        
        uploaded_files = []
        total_size = 0
        
        for file in files:
            try:
                # Generate unique file ID
                file_id = str(uuid.uuid4())
                
                # Log file details
                file_size = 0
                if hasattr(file, 'size') and file.size:
                    file_size = file.size
                elif hasattr(file, 'file'):
                    # Try to get file size
                    current_pos = file.file.tell()
                    file.file.seek(0, 2)  # Seek to end
                    file_size = file.file.tell()
                    file.file.seek(current_pos)  # Reset position
                
                total_size += file_size
                
                upload_logger.info(f"UPLOAD FILE: {file.filename} - Size: {file_size} bytes - Type: {file.content_type} - ID: {file_id}")
                
                # Save file (this would be implemented with actual file storage)
                file_path = f"projects/{project_id}/data/{file_id}_{file.filename}"
                
                # Create media file record
                media_file = MediaFile(
                    file_id=file_id,
                    project_id=project_id,
                    uploaded_by=str(user_id),
                    filename=file.filename,
                    original_filename=file.filename,
                    file_path=file_path,
                    file_size=file_size,
                    mime_type=file.content_type or "application/octet-stream",
                    media_type="text",  # Would be determined from content
                    checksum="placeholder_checksum"
                )
                
                await media_file.insert()
                upload_logger.info(f"UPLOAD SUCCESS: File {file.filename} saved to database with ID {file_id}")
                
            except Exception as e:
                upload_logger.error(f"UPLOAD ERROR: Failed to upload {file.filename} - Error: {str(e)}")
                continue
            
            # Create data sample record
            sample = DataSample(
                project_id=project_id,
                sample_id=str(uuid.uuid4()),
                data_type=project["data_type"],
                file_path=file_path,
                original_filename=file.filename
            )
            
            await sample.insert()
            uploaded_files.append(media_file.dict())
        
        # Log upload completion summary
        upload_logger.info(f"UPLOAD COMPLETE: User {user_id} uploaded {len(uploaded_files)}/{len(files)} files to project {project_id} - Total size: {total_size} bytes")
        
        return uploaded_files
    
    async def get_project_data(
        self, 
        project_id: str, 
        user_id: str, 
        limit: int = 50, 
        offset: int = 0
    ) -> List[Dict[str, Any]]:
        """Get project data samples"""
        project = await self.get_project(project_id, user_id)
        if not project:
            return []
        
        samples = await DataSample.find(
            DataSample.project_id == project_id
        ).skip(offset).limit(limit).to_list()
        
        return [sample.dict() for sample in samples]
    
    async def get_project_stats(self, project_id: str, user_id: str) -> Dict[str, Any]:
        """Get project statistics"""
        project = await self.get_project(project_id, user_id)
        if not project:
            return {}
        
        stats = await ProjectStats.find_one(ProjectStats.project_id == project_id)
        if not stats:
            stats = ProjectStats(project_id=project_id)
            await stats.insert()
        
        return stats.dict()
    
    async def invite_collaborator(
        self, 
        project_id: str, 
        user_id: str, 
        invitation_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Invite collaborator to project"""
        # This would implement actual invitation logic
        return {"status": "invitation_sent"}
    
    async def get_project_team(self, project_id: str, user_id: str) -> List[Dict[str, Any]]:
        """Get project team members"""
        project = await self.get_project(project_id, user_id)
        if not project:
            return []
        
        team_members = []
        for member_id in project.get("team_members", []):
            user = await User.get(member_id)
            if user:
                team_members.append({
                    "id": str(user.id),
                    "username": user.username,
                    "fname": user.fname,
                    "lname": user.lname,
                    "role": user.role
                })
        
        return team_members
    
    async def export_project_data(
        self, 
        project_id: str, 
        user_id: str, 
        export_options: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Export project data and annotations"""
        # This would implement actual export logic
        return {"export_url": f"/exports/{project_id}.zip"}
    
    async def clone_project(
        self, 
        project_id: str, 
        user_id: str, 
        clone_options: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Clone an existing project"""
        original_project = await self.get_project(project_id, user_id)
        if not original_project:
            return None
        
        # Create cloned project
        cloned_data = original_project.copy()
        cloned_data["name"] = f"{original_project['name']} (Clone)"
        cloned_data["owner_id"] = str(user_id)
        
        return await self.create_project(user_id, cloned_data)
    
    async def assign_team_members(self, project_id: str, assignment_data: Dict[str, Any]) -> Dict[str, Any]:
        """Assign team members to project"""
        from bson import ObjectId
        
        try:
            project = await Project.get(ObjectId(project_id))
            if not project:
                return None
            
            # Extract annotator and validator IDs
            annotator_ids = assignment_data.get("annotator_ids", [])
            validator_ids = assignment_data.get("validator_ids", [])
            
            # Update team members list
            all_member_ids = list(set(annotator_ids + validator_ids))
            project.team_members = all_member_ids
            
            await project.save()
            
            return {
                "project_id": str(project.id),
                "assigned_users": all_member_ids,
                "annotators": annotator_ids,
                "validators": validator_ids,
                "assignment_type": assignment_data.get("assignment_type", "manual")
            }
            
        except Exception as e:
            return None
    
    async def set_annotation_requirements(self, project_id: str, requirements_data: Dict[str, Any]) -> Dict[str, Any]:
        """Set annotation requirements for project"""
        from bson import ObjectId
        
        try:
            project = await Project.get(ObjectId(project_id))
            if not project:
                return None
            
            # Update annotation requirements
            from ..schemas.project import AnnotationRequirement
            annotation_requirements = []
            
            for req_type in requirements_data.get("annotation_types", []):
                annotation_requirements.append(AnnotationRequirement(
                    type=req_type,
                    required=True,
                    instructions=requirements_data.get("instructions", "")
                ))
            
            project.annotation_requirements = annotation_requirements
            await project.save()
            
            return project.dict()
            
        except Exception as e:
            return None
