#!/usr/bin/env python3
"""
Initialize database with test users for development and testing
"""

import asyncio
import sys
from datetime import datetime
from app.core.database import init_db
from app.schemas.user import User, UserRole
from app.core.security import get_password_hash

async def create_test_users():
    """Create test users for development and testing"""
    
    print("🔧 Initializing database...")
    await init_db()
    
    # Test users to create
    test_users = [
        {
            "username": "admin_user",
            "email": "admin@test.com",
            "password": "admin123",
            "fname": "Admin",
            "lname": "User",
            "role": ["admin"],
            "skills": {
                "languages": ["en", "fr", "es"],
                "domains": ["general", "technical"],
                "specializations": ["all_types"]
            }
        },
        {
            "username": "test_annotator",
            "email": "annotator@test.com", 
            "password": "testpass123",
            "fname": "Test",
            "lname": "Annotator",
            "role": ["annotator"],
            "skills": {
                "languages": ["en"],
                "domains": ["general"],
                "specializations": ["translation", "sentiment_analysis", "response_ranking"]
            }
        },
        {
            "username": "test_validator",
            "email": "validator@test.com",
            "password": "validpass123", 
            "fname": "Test",
            "lname": "Validator",
            "role": ["validator"],
            "skills": {
                "languages": ["en", "fr"],
                "domains": ["general", "technical"],
                "specializations": ["validation", "safety_assessment", "quality_scoring"]
            }
        }
    ]
    
    print("👥 Creating test users...")
    
    for user_data in test_users:
        # Check if user already exists
        existing_user = await User.find_one(User.email == user_data["email"])
        
        if existing_user:
            print(f"  ⚠️  User {user_data['username']} already exists, skipping...")
            continue
            
        # Create new user
        user = User(
            username=user_data["username"],
            email=user_data["email"],
            password_hash=get_password_hash(user_data["password"]),
            fname=user_data["fname"],
            lname=user_data["lname"],
            role=user_data["role"],
            skills=user_data["skills"],
            is_active=True,
            is_verified=True,
            created_at=datetime.utcnow()
        )
        
        await user.insert()
        print(f"  ✅ Created user: {user_data['username']} ({user_data['email']})")
    
    print("\n🎉 Database initialization complete!")
    print("\n📋 Test Users Created:")
    print("  👨‍💼 Admin: admin_user / admin123")
    print("  ✏️  Annotator: test_annotator / testpass123") 
    print("  ✅ Validator: test_validator / validpass123")
    print("\n🚀 You can now run API tests!")

async def main():
    """Main initialization function"""
    try:
        await create_test_users()
    except Exception as e:
        print(f"❌ Error during initialization: {e}")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())
