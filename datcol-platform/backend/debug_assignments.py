#!/usr/bin/env python3
"""
Debug tasks and assignments
"""
import requests
import json

def debug_tasks_assignments():
    """Debug what tasks and assignments exist"""
    
    # Login
    print("Logging in...")
    login_response = requests.post("http://127.0.0.1:8001/api/v1/auth/login", 
                                   data={"username": "admin", "password": "admin123"})
    
    if login_response.status_code != 200:
        print(f"Failed to login")
        return
    
    token = login_response.json().get("access_token")
    headers = {"Authorization": f"Bearer {token}"}
    
    # Check tasks
    print("\n=== ALL TASKS ===")
    response = requests.get("http://127.0.0.1:8001/api/v1/admin/tasks", headers=headers)
    if response.status_code == 200:
        tasks_data = response.json()
        if isinstance(tasks_data, list):
            tasks = tasks_data
        else:
            tasks = tasks_data.get("tasks", [])
        
        print(f"Found {len(tasks)} tasks:")
        for task in tasks:
            assigned = task.get('assigned_to', 'None')
            print(f"  - {task.get('title', 'No title')}: {task.get('status', 'unknown')} -> Assigned: {assigned}")
    else:
        print(f"Failed to get tasks: {response.status_code}")
    
    # Check assignments directly
    print("\n=== ASSIGNMENTS ===")
    response = requests.get("http://127.0.0.1:8001/api/v1/admin/assignments", headers=headers)
    if response.status_code == 200:
        assignments = response.json().get("assignments", [])
        print(f"Found {len(assignments)} assignments:")
        for assignment in assignments:
            print(f"  - {assignment.get('task_title', 'Unknown')}: {assignment.get('user_name', 'Unknown')} ({assignment.get('status', 'unknown')})")
    else:
        print(f"Failed to get assignments: {response.status_code} - {response.text}")
    
    # Check users
    print("\n=== USERS ===")
    response = requests.get("http://127.0.0.1:8001/api/v1/admin/users", headers=headers)
    if response.status_code == 200:
        users_data = response.json()
        if isinstance(users_data, dict):
            users = users_data.get("users", [])
        else:
            users = users_data
        print(f"Found {len(users)} users:")
        for user in users:
            print(f"  - {user.get('fname', '')} {user.get('lname', '')} ({user.get('username', 'unknown')}) - ID: {user.get('id', 'unknown')}")
    else:
        print(f"Failed to get users: {response.status_code}")

if __name__ == "__main__":
    debug_tasks_assignments()
