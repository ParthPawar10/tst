from typing import List, Optional, Dict, Any
from ..schemas.user import User, UserStats
from ..schemas.system import Notification, ActivityLog


class UserService:
    """Service class for user-related operations"""
    
    async def get_user_profile(self, user_id: str) -> Dict[str, Any]:
        """Get detailed user profile"""
        user = await User.get(user_id)
        if not user:
            return None
            
        # Get user stats
        stats = await UserStats.find_one(UserStats.user_id == str(user_id))
        
        return {
            "id": str(user.id),
            "username": user.username,
            "email": user.email,
            "fname": user.fname,
            "lname": user.lname,
            "role": user.role,
            "bio": user.bio,
            "profile_photo": user.profile_photo,
            "skills": user.skills,
            "qualification_level": user.qualification_level,
            "verified_languages": user.verified_languages,
            "is_verified": user.is_verified,
            "created_at": user.created_at,
            "last_login": user.last_login,
            "stats": stats.dict() if stats else None
        }
    
    async def update_profile(self, user_id: str, profile_data: Dict[str, Any]) -> Dict[str, Any]:
        """Update user profile information"""
        user = await User.get(user_id)
        if not user:
            return None
            
        # Update allowed fields
        allowed_fields = [
            'fname', 'lname', 'bio', 'profile_photo', 'timezone',
            'availability_hours', 'preferred_data_types'
        ]
        
        for field in allowed_fields:
            if field in profile_data:
                setattr(user, field, profile_data[field])
        
        await user.save()
        return await self.get_user_profile(user_id)
    
    async def get_user_stats(self, user_id: str) -> Dict[str, Any]:
        """Get user statistics"""
        stats = await UserStats.find_one(UserStats.user_id == str(user_id))
        if not stats:
            # Create initial stats if they don't exist
            stats = UserStats(user_id=str(user_id))
            await stats.insert()
        
        return stats.dict()
    
    async def get_leaderboard(self, limit: int, category: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get user leaderboard"""
        # This is a placeholder - implement actual leaderboard logic
        return []
    
    async def get_user_activities(self, user_id: str, limit: int, offset: int) -> List[Dict[str, Any]]:
        """Get user activity history"""
        activities = await ActivityLog.find(
            ActivityLog.user_id == str(user_id)
        ).sort(-ActivityLog.timestamp).skip(offset).limit(limit).to_list()
        
        return [activity.dict() for activity in activities]
    
    async def update_skills(self, user_id: str, skills_data: Dict[str, Any]) -> User:
        """Update user skills"""
        user = await User.get(user_id)
        if not user:
            return None
            
        if 'skills' in skills_data:
            user.skills = skills_data['skills']
        if 'qualification_level' in skills_data:
            user.qualification_level = skills_data['qualification_level']
        if 'verified_languages' in skills_data:
            user.verified_languages = skills_data['verified_languages']
        if 'annotation_capabilities' in skills_data:
            user.annotation_capabilities = skills_data['annotation_capabilities']
        
        await user.save()
        return user
    
    async def get_notifications(self, user_id: str, unread_only: bool, limit: int) -> List[Dict[str, Any]]:
        """Get user notifications"""
        query = {"user_id": str(user_id)}
        if unread_only:
            query["is_read"] = False
            
        notifications = await Notification.find(query).sort(-Notification.created_at).limit(limit).to_list()
        return [notification.dict() for notification in notifications]
    
    async def mark_notification_read(self, user_id: str, notification_id: str) -> bool:
        """Mark notification as read"""
        notification = await Notification.find_one({
            "notification_id": notification_id,
            "user_id": str(user_id)
        })
        
        if notification:
            notification.is_read = True
            await notification.save()
            return True
        return False
    
    async def get_achievements(self, user_id: str) -> Dict[str, Any]:
        """Get user achievements"""
        stats = await UserStats.find_one(UserStats.user_id == str(user_id))
        if stats:
            return {
                "badges_earned": stats.badges_earned,
                "certifications": stats.certifications
            }
        return {"badges_earned": [], "certifications": []}
    
    async def update_preferences(self, user_id: str, preferences: Dict[str, Any]) -> Dict[str, Any]:
        """Update user preferences"""
        user = await User.get(user_id)
        if not user:
            return None
            
        # Store preferences in a custom field or separate collection
        # For now, we'll return the preferences as received
        return preferences
    
    async def get_available_annotators(self, project_id: str, skills_filter: Optional[str] = None, language_filter: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get available annotators for assignment"""
        try:
            # Build query to find annotators
            query = {
                "role": {"$in": ["annotator", "validator"]},
                "is_active": True
            }
            
            # Add skills filter if provided
            if skills_filter:
                query["skills"] = {"$in": [skills_filter]}
            
            # Add language filter if provided  
            if language_filter:
                query["languages"] = {"$in": [language_filter]}
            
            users = await User.find(query).to_list()
            
            # Convert to annotator format
            annotators = []
            for user in users:
                annotators.append({
                    "id": str(user.id),
                    "username": user.username,
                    "fname": user.fname or "",
                    "lname": user.lname or "",
                    "email": user.email,
                    "role": user.role,
                    "skills": user.skills or [],
                    "languages": user.languages or [],
                    "rating": getattr(user, 'rating', 4.5),  # Default rating
                    "availability": "available"
                })
            
            return annotators
            
        except Exception as e:
            print(f"Error getting available annotators: {e}")
            return []
