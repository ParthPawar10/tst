from fastapi import APIRouter, Depends, HTTPException, status, Query
from typing import List, Optional
from ..core.security import get_current_user
from ..schemas.user import User, UserRole, UserStats
from ..services.user_service import UserService

router = APIRouter()


@router.get("/profile", response_model=dict)
async def get_user_profile(current_user: User = Depends(get_current_user)):
    """Get current user profile with detailed information"""
    user_service = UserService()
    profile = await user_service.get_user_profile(current_user.id)
    return profile


@router.put("/profile")
async def update_user_profile(
    profile_data: dict,
    current_user: User = Depends(get_current_user)
):
    """Update user profile information"""
    user_service = UserService()
    updated_user = await user_service.update_profile(current_user.id, profile_data)
    return {"message": "Profile updated successfully", "user": updated_user}


@router.get("/stats")
async def get_user_stats(current_user: User = Depends(get_current_user)):
    """Get user statistics and performance metrics"""
    user_service = UserService()
    stats = await user_service.get_user_stats(current_user.id)
    return stats


@router.get("/leaderboard")
async def get_leaderboard(
    limit: int = Query(10, ge=1, le=100),
    category: Optional[str] = Query(None, description="Filter by category")
):
    """Get user leaderboard"""
    user_service = UserService()
    leaderboard = await user_service.get_leaderboard(limit, category)
    return leaderboard


@router.get("/activity")
async def get_user_activity(
    current_user: User = Depends(get_current_user),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0)
):
    """Get user activity history"""
    user_service = UserService()
    activities = await user_service.get_user_activities(
        current_user.id, limit, offset
    )
    return activities


@router.post("/skills")
async def update_user_skills(
    skills_data: dict,
    current_user: User = Depends(get_current_user)
):
    """Update user skills and qualifications"""
    user_service = UserService()
    updated_user = await user_service.update_skills(current_user.id, skills_data)
    return {"message": "Skills updated successfully", "skills": updated_user.skills}


@router.get("/notifications")
async def get_user_notifications(
    current_user: User = Depends(get_current_user),
    unread_only: bool = Query(False),
    limit: int = Query(20, ge=1, le=100)
):
    """Get user notifications"""
    user_service = UserService()
    notifications = await user_service.get_notifications(
        current_user.id, unread_only, limit
    )
    return notifications


@router.put("/notifications/{notification_id}/read")
async def mark_notification_read(
    notification_id: str,
    current_user: User = Depends(get_current_user)
):
    """Mark notification as read"""
    user_service = UserService()
    await user_service.mark_notification_read(current_user.id, notification_id)
    return {"message": "Notification marked as read"}


@router.get("/achievements")
async def get_user_achievements(current_user: User = Depends(get_current_user)):
    """Get user achievements and badges"""
    user_service = UserService()
    achievements = await user_service.get_achievements(current_user.id)
    return achievements


@router.post("/preferences")
async def update_user_preferences(
    preferences: dict,
    current_user: User = Depends(get_current_user)
):
    """Update user preferences and settings"""
    user_service = UserService()
    updated_prefs = await user_service.update_preferences(current_user.id, preferences)
    return {"message": "Preferences updated", "preferences": updated_prefs}
