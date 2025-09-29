#!/usr/bin/env python3
"""
Create sample tasks and test assignments
"""
import asyncio
import requests
import json
from datetime import datetime, timedelta

async def create_sample_tasks_and_test():
    """Create sample tasks and test assignment functionality"""
    
    # Login
    print("Logging in...")
    login_response = requests.post("http://127.0.0.1:8001/api/v1/auth/login", 
                                   data={"username": "admin", "password": "admin123"})
    
    if login_response.status_code != 200:
        print(f"Failed to login: {login_response.status_code}")
        return
    
    token = login_response.json().get("access_token")
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    
    # Get projects
    projects_response = requests.get("http://127.0.0.1:8001/api/v1/admin/projects", headers=headers)
    if projects_response.status_code != 200:
        print("Failed to get projects")
        return
    
    projects = projects_response.json().get("projects", [])
    if not projects:
        print("No projects found")
        return
    
    project_id = projects[0]["id"]
    print(f"Using project: {projects[0]['name']} (ID: {project_id})")
    
    # Create some sample tasks
    print("\nCreating sample tasks...")
    task_data_list = [
        {
            "title": "Transcribe Audio Sample 1",
            "description": "Transcribe customer service call recording",
            "task_type": "transcription",
            "project_id": project_id,
            "data_type": "audio",
            "content": "Audio file: customer_call_001.mp3",
            "priority": "high",
            "estimated_time": 15
        },
        {
            "title": "Classify Text Document 1",
            "description": "Classify document sentiment",
            "task_type": "text_classification",
            "project_id": project_id,
            "data_type": "text", 
            "content": "This product is amazing! I love the features and quality.",
            "priority": "medium",
            "estimated_time": 5
        },
        {
            "title": "Translate Text Snippet",
            "description": "Translate from English to Spanish",
            "task_type": "translation",
            "project_id": project_id,
            "data_type": "text",
            "content": "Welcome to our customer service portal.",
            "priority": "medium",
            "estimated_time": 10
        },
        {
            "title": "Annotate Image Content",
            "description": "Identify objects in the image",
            "task_type": "image_annotation",
            "project_id": project_id,
            "data_type": "image",
            "content": "Image file: product_image_001.jpg",
            "priority": "low",
            "estimated_time": 8
        },
        {
            "title": "Quality Check Review",
            "description": "Review previous annotations for quality",
            "task_type": "quality_check",
            "project_id": project_id,
            "data_type": "text",
            "content": "Review annotation batch #1",
            "priority": "high",
            "estimated_time": 20
        }
    ]
    
    created_tasks = []
    for i, task_data in enumerate(task_data_list):
        response = requests.post("http://127.0.0.1:8001/api/v1/admin/tasks", 
                               json=task_data, headers=headers)
        
        if response.status_code == 201:
            task = response.json().get("task", {})
            created_tasks.append(task)
            print(f"  ✅ Created task {i+1}: {task.get('title', 'Unknown')}")
        else:
            print(f"  ❌ Failed to create task {i+1}: {response.status_code}")
    
    print(f"\nCreated {len(created_tasks)} tasks")
    
    # Test auto-assignment
    print("\n🤖 Testing auto-assignment...")
    auto_assign_data = {
        "strategy": "skill_based",
        "max_tasks_per_user": 3,
        "max_tasks": 10
    }
    
    response = requests.post(f"http://127.0.0.1:8001/api/v1/admin/auto-assign?project_id={project_id}",
                           json=auto_assign_data, headers=headers)
    
    if response.status_code == 200:
        result = response.json().get("assignment", {})
        print(f"✅ Auto-assignment successful!")
        print(f"   Strategy: {result.get('assignment_strategy', 'unknown')}")
        print(f"   Tasks assigned: {result.get('tasks_assigned', 0)}")
        print(f"   Users involved: {result.get('users_assigned', 0)}")
        print(f"   Message: {result.get('message', 'No message')}")
        
        if result.get('assignment_distribution'):
            print("   Distribution:")
            for user_id, count in result.get('assignment_distribution', {}).items():
                print(f"     - User {user_id}: {count} tasks")
    else:
        print(f"❌ Auto-assignment failed: {response.status_code} - {response.text}")
    
    # Check updated assignments
    print("\n📋 Checking assignments after auto-assignment...")
    response = requests.get("http://127.0.0.1:8001/api/v1/admin/assignments", headers=headers)
    if response.status_code == 200:
        assignments = response.json().get("assignments", [])
        print(f"Found {len(assignments)} assignments:")
        for assignment in assignments:
            print(f"  - {assignment.get('task_title', 'Unknown Task')} → {assignment.get('user_name', 'Unknown User')} ({assignment.get('status', 'unknown')})")
    
    # Check updated recommendations
    print("\n💡 Updated assignment recommendations...")
    response = requests.get("http://127.0.0.1:8001/api/v1/admin/assignment-recommendations", headers=headers)
    if response.status_code == 200:
        recommendations = response.json().get("recommendations", [])
        print(f"Found {len(recommendations)} recommendations:")
        for rec in recommendations[:5]:
            print(f"  - {rec['type'].upper()}: {rec['message']}")
    
    print("\n🎉 Assignment testing completed!")

if __name__ == "__main__":
    asyncio.run(create_sample_tasks_and_test())
