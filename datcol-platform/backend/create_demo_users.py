#!/usr/bin/env python3
"""
Create demo users for the DataCol Platform
"""

import json
import os
import uuid
from datetime import datetime
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def create_demo_users():
    """Create demo users for testing"""
    
    # Demo users data
    demo_users = [
        {
            "username": "annotator1",
            "fname": "John",
            "lname": "Doe",
            "email": "john.doe@example.com",
            "password": "password123",
            "role": ["annotator"],
            "languages": ["en", "es"],
            "skills": ["text analysis", "sentiment analysis"]
        },
        {
            "username": "annotator2",
            "fname": "Jane",
            "lname": "Smith",
            "email": "jane.smith@example.com",
            "password": "password123",
            "role": ["annotator"],
            "languages": ["en", "fr"],
            "skills": ["text classification", "NER"]
        },
        {
            "username": "validator1",
            "fname": "Mike",
            "lname": "Johnson",
            "email": "mike.johnson@example.com",
            "password": "password123",
            "role": ["validator", "annotator"],
            "languages": ["en"],
            "skills": ["validation", "quality control", "text analysis"]
        },
        {
            "username": "annotator3",
            "fname": "Sarah",
            "lname": "Wilson",
            "email": "sarah.wilson@example.com",
            "password": "password123",
            "role": ["annotator"],
            "languages": ["en", "de", "it"],
            "skills": ["multilingual text analysis", "translation"]
        },
        {
            "username": "reviewer1",
            "fname": "David",
            "lname": "Brown",
            "email": "david.brown@example.com",
            "password": "password123",
            "role": ["reviewer", "validator"],
            "languages": ["en", "es", "pt"],
            "skills": ["review", "validation", "quality assurance"]
        }
    ]
    
    # Load existing users
    users = []
    if os.path.exists("users.json"):
        with open("users.json", 'r') as f:
            users = json.load(f)
    
    created_count = 0
    
    for user_data in demo_users:
        # Check if user already exists
        existing_user = next((u for u in users if u.get("username") == user_data["username"] or u.get("email") == user_data["email"]), None)
        if existing_user:
            print(f"User {user_data['username']} already exists, skipping...")
            continue
        
        # Create new user
        new_user = {
            "id": str(uuid.uuid4()),
            "username": user_data["username"],
            "fname": user_data["fname"],
            "lname": user_data["lname"],
            "email": user_data["email"],
            "password": pwd_context.hash(user_data["password"]),
            "role": user_data["role"],
            "languages": user_data["languages"],
            "skills": user_data["skills"],
            "is_active": True,
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat()
        }
        
        users.append(new_user)
        created_count += 1
        print(f"Created user: {user_data['username']} ({user_data['fname']} {user_data['lname']})")
    
    # Save users
    with open("users.json", 'w') as f:
        json.dump(users, f, indent=2, default=str)
    
    print(f"\nDemo users creation completed!")
    print(f"Created {created_count} new users")
    print(f"Total users in system: {len(users)}")
    
    print("\n=== Demo User Credentials ===")
    for user_data in demo_users:
        print(f"Username: {user_data['username']} | Password: password123 | Role: {', '.join(user_data['role'])}")

if __name__ == "__main__":
    create_demo_users()
