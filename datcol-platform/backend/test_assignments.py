#!/usr/bin/env python3
"""
Test script for assignment functionality
"""
import requests
import json

def test_assignment_features():
    """Test all assignment-related endpoints"""
    
    # Login to get auth token
    print("Logging in...")
    login_response = requests.post("http://127.0.0.1:8001/api/v1/auth/login", 
                                   data={"username": "admin", "password": "admin123"})
    
    if login_response.status_code != 200:
        print(f"Failed to login: {login_response.status_code} - {login_response.text}")
        return
    
    token = login_response.json().get("access_token")
    headers = {"Authorization": f"Bearer {token}"}
    
    print("Testing assignment features with actual MongoDB data...")
    
    # 1. Test available annotators
    print("\n1. Getting available annotators...")
    response = requests.get("http://127.0.0.1:8001/api/v1/admin/available-annotators", headers=headers)
    if response.status_code == 200:
        annotators = response.json().get("annotators", [])
        print(f"Found {len(annotators)} annotators:")
        for ann in annotators[:3]:  # Show first 3
            print(f"  - {ann['fname']} {ann['lname']} ({ann['username']}) - {ann['availability']} - {ann['current_tasks']}/{ann['max_tasks']} tasks")
    else:
        print(f"Failed: {response.status_code} - {response.text}")
    
    # 2. Test assignment recommendations
    print("\n2. Getting assignment recommendations...")
    response = requests.get("http://127.0.0.1:8001/api/v1/admin/assignment-recommendations", headers=headers)
    if response.status_code == 200:
        recommendations = response.json().get("recommendations", [])
        print(f"Found {len(recommendations)} recommendations:")
        for rec in recommendations[:5]:  # Show first 5
            print(f"  - {rec['type'].upper()}: {rec['message']}")
    else:
        print(f"Failed: {response.status_code} - {response.text}")
    
    # 3. Test getting all assignments
    print("\n3. Getting current assignments...")
    response = requests.get("http://127.0.0.1:8001/api/v1/admin/assignments", headers=headers)
    if response.status_code == 200:
        assignments = response.json().get("assignments", [])
        print(f"Found {len(assignments)} assignments:")
        for assignment in assignments[:3]:  # Show first 3
            print(f"  - Task: {assignment.get('task_title', 'Unknown')} -> User: {assignment.get('user_name', 'Unknown')} ({assignment.get('status', 'unknown')})")
    else:
        print(f"Failed: {response.status_code} - {response.text}")
    
    # 4. Test auto-assignment (if there are available tasks and users)
    print("\n4. Testing auto-assignment...")
    
    # Get projects to find one with tasks
    projects_response = requests.get("http://127.0.0.1:8001/api/v1/admin/projects", headers=headers)
    if projects_response.status_code == 200:
        projects = projects_response.json().get("projects", [])
        if projects:
            project_id = projects[0]["id"]
            
            auto_assign_data = {
                "strategy": "round_robin",
                "max_tasks_per_user": 2,
                "max_tasks": 5
            }
            
            response = requests.post(f"http://127.0.0.1:8001/api/v1/admin/auto-assign?project_id={project_id}",
                                   json=auto_assign_data, headers=headers)
            
            if response.status_code == 200:
                result = response.json().get("assignment", {})
                print(f"Auto-assignment result: {result.get('message', 'Success')}")
                print(f"  - Tasks assigned: {result.get('tasks_assigned', 0)}")
                print(f"  - Users involved: {result.get('users_assigned', 0)}")
            else:
                print(f"Auto-assignment failed: {response.status_code} - {response.text}")
    
    print("\n✅ Assignment feature testing completed!")

if __name__ == "__main__":
    test_assignment_features()
