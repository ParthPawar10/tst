#!/usr/bin/env python3
"""
Test script to reproduce the project update error
"""
import asyncio
import requests
import json

async def test_project_update():
    """Test project update to identify the 500 error"""
    
    # First, login to get a valid token
    print("Logging in to get auth token...")
    login_response = requests.post("http://127.0.0.1:8001/api/v1/auth/login", 
                                   data={"username": "admin", "password": "admin123"})
    
    if login_response.status_code != 200:
        print(f"Failed to login: {login_response.status_code} - {login_response.text}")
        return
        
    token = login_response.json().get("access_token")
    if not token:
        print("No access token in login response")
        return
        
    print(f"Login successful, got token")
    
    # Now get projects
    print("Getting existing projects...")
    response = requests.get("http://127.0.0.1:8001/api/v1/admin/projects", 
                           headers={"Authorization": f"Bearer {token}"})
    
    if response.status_code != 200:
        print(f"Failed to get projects: {response.status_code} - {response.text}")
        return
        
    projects = response.json().get("projects", [])
    if not projects:
        print("No projects found to update")
        return
        
    project = projects[0]
    project_id = project["id"]
    print(f"Testing update for project: {project_id} - {project.get('name', 'Unknown')}")
    
    # Prepare update data
    update_data = {
        "title": project.get("title", project.get("name", "Updated Project")),
        "description": "Updated description via test script",
        "data_types": [project.get("type", "text")],
        "languages": project.get("target_languages", ["en"]),
        "guidelines": "Updated guidelines",
        "quality_threshold": 0.8,
        "status": "active",
        "total_tasks": project.get("total_tasks", 10),
        "completed_tasks": project.get("completed_tasks", 0)
    }
    
    print(f"Sending update data: {json.dumps(update_data, indent=2)}")
    
    # Make the update request
    response = requests.put(f"http://127.0.0.1:8001/api/v1/admin/projects/{project_id}",
                           json=update_data,
                           headers={
                               "Authorization": f"Bearer {token}",
                               "Content-Type": "application/json"
                           })
    
    print(f"Response status: {response.status_code}")
    print(f"Response text: {response.text}")
    
    if response.status_code == 200:
        print("Update successful!")
        result = response.json()
        print(f"Updated project: {json.dumps(result, indent=2)}")
    else:
        print(f"Update failed with status {response.status_code}")

if __name__ == "__main__":
    asyncio.run(test_project_update())
