from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import timedelta
import logging

from ..core.security import (
    create_access_token,
    verify_password,
    get_password_hash,
    get_current_user,
    ACCESS_TOKEN_EXPIRE_MINUTES
)
from ..schemas.user import User, UserRole

router = APIRouter()


class UserRegistration(BaseModel):
    fname: str
    lname: str
    username: str
    email: EmailStr
    password: str
    role: Optional[UserRole] = UserRole.ANNOTATOR
    bio: Optional[str] = None


class UserLogin(BaseModel):
    username: str
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str
    expires_in: int
    user: dict


class PasswordReset(BaseModel):
    email: EmailStr


class PasswordChange(BaseModel):
    current_password: str
    new_password: str


@router.post("/register", response_model=Token, status_code=status.HTTP_201_CREATED)
async def register_user(user_data: UserRegistration, request: Request = None):
    """Register a new user"""
    
    security_logger = logging.getLogger("datcol-security")
    client_ip = request.client.host if request and request.client else "unknown"
    
    security_logger.info(f"REGISTRATION ATTEMPT: Username: {user_data.username}, Email: {user_data.email} from IP: {client_ip}")
    
    # Check if username already exists
    existing_user = await User.find_one(User.username == user_data.username)
    if existing_user:
        security_logger.warning(f"REGISTRATION FAILED: Username {user_data.username} already exists from IP: {client_ip}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already registered"
        )
    
    # Check if email already exists
    existing_email = await User.find_one(User.email == user_data.email)
    if existing_email:
        security_logger.warning(f"REGISTRATION FAILED: Email {user_data.email} already exists from IP: {client_ip}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Create new user
    user = User(
        fname=user_data.fname,
        lname=user_data.lname,
        username=user_data.username,
        email=user_data.email,
        password_hash=get_password_hash(user_data.password),
        role=[user_data.role],
        bio=user_data.bio
    )
    
    await user.insert()
    
    security_logger.info(f"REGISTRATION SUCCESS: User {user.username} (ID: {user.id}) registered with role {user_data.role} from IP: {client_ip}")
    
    # Create access token
    access_token = create_access_token(
        data={"sub": user.username},
        expires_delta=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "expires_in": ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        "user": {
            "id": str(user.id),
            "username": user.username,
            "email": user.email,
            "fname": user.fname,
            "lname": user.lname,
            "role": user.role
        }
    }


@router.post("/login", response_model=Token)
async def login_user(form_data: OAuth2PasswordRequestForm = Depends(), request: Request = None):
    """Login user with username/email and password"""
    
    api_logger = logging.getLogger("datcol-api")
    security_logger = logging.getLogger("datcol-security")
    client_ip = request.client.host if request and request.client else "unknown"
    
    security_logger.info(f"LOGIN ATTEMPT: Username/Email: {form_data.username} from IP: {client_ip}")
    
    # Find user by username or email
    user = await User.find_one(
        {"$or": [
            {"username": form_data.username},
            {"email": form_data.username}
        ]}
    )
    
    if not user or not verify_password(form_data.password, user.password_hash):
        security_logger.warning(f"LOGIN FAILED: Invalid credentials for {form_data.username} from IP: {client_ip}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if not user.is_active:
        security_logger.warning(f"LOGIN FAILED: Inactive user {user.username} from IP: {client_ip}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive user"
        )
    
    # Update last login
    user.last_login = user.last_updated
    await user.save()
    
    security_logger.info(f"LOGIN SUCCESS: User {user.username} (ID: {user.id}) from IP: {client_ip}")
    
    # Create access token
    access_token = create_access_token(
        data={"sub": user.username},
        expires_delta=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "expires_in": ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        "user": {
            "id": str(user.id),
            "username": user.username,
            "email": user.email,
            "fname": user.fname,
            "lname": user.lname,
            "role": user.role
        }
    }


@router.post("/logout")
async def logout_user(current_user: User = Depends(get_current_user)):
    """Logout current user"""
    # In a more complete implementation, you would invalidate the token
    # For now, we'll just return a success message
    return {"message": "Successfully logged out"}


@router.get("/me", response_model=dict)
async def get_current_user_profile(current_user: User = Depends(get_current_user)):
    """Get current user profile"""
    return {
        "id": str(current_user.id),
        "username": current_user.username,
        "email": current_user.email,
        "fname": current_user.fname,
        "lname": current_user.lname,
        "role": current_user.role,
        "bio": current_user.bio,
        "skills": current_user.skills,
        "qualification_level": current_user.qualification_level,
        "is_verified": current_user.is_verified,
        "created_at": current_user.created_at,
        "last_login": current_user.last_login
    }


@router.post("/password-reset")
async def request_password_reset(data: PasswordReset):
    """Request password reset"""
    user = await User.find_one(User.email == data.email)
    if not user:
        # Don't reveal if email exists or not for security
        return {"message": "If the email exists, a password reset link will be sent"}
    
    # In a complete implementation, you would send an email with a reset token
    # For now, we'll just return a success message
    return {"message": "Password reset link sent to your email"}


@router.post("/change-password")
async def change_password(
    data: PasswordChange,
    current_user: User = Depends(get_current_user)
):
    """Change user password"""
    
    # Verify current password
    if not verify_password(data.current_password, current_user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Incorrect current password"
        )
    
    # Update password
    current_user.password_hash = get_password_hash(data.new_password)
    await current_user.save()
    
    return {"message": "Password successfully changed"}


@router.post("/refresh-token")
async def refresh_access_token(current_user: User = Depends(get_current_user)):
    """Refresh access token"""
    
    # Create new access token
    access_token = create_access_token(
        data={"sub": current_user.username},
        expires_delta=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "expires_in": ACCESS_TOKEN_EXPIRE_MINUTES * 60
    }
