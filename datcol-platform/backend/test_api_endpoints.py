#!/usr/bin/env python3
"""
Test script to verify API endpoints are working correctly
"""

import requests
import json

BASE_URL = "http://localhost:8001/api/v1"

def test_login():
    """Test login endpoint"""
    # Login data
    form_data = {
        'username': 'admin',
        'password': 'admin123'
    }
    
    try:
        response = requests.post(f"{BASE_URL}/auth/login", data=form_data)
        print(f"Login Response Status: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print("Login successful!")
            print(f"Token type: {data.get('token_type')}")
            return data.get('access_token')
        else:
            print(f"Login failed: {response.text}")
            return None
    except Exception as e:
        print(f"Login error: {e}")
        return None

def test_create_project(token):
    """Test project creation"""
    if not token:
        print("No token available, skipping project creation test")
        return
    
    headers = {
        'Authorization': f'Bearer {token}',
        'Content-Type': 'application/json'
    }
    
    project_data = {
        "title": "Test Project",
        "description": "A test project created via API",
        "data_types": ["text"],
        "languages": ["en"],
        "status": "active"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/admin/projects", 
                               json=project_data, 
                               headers=headers)
        print(f"Create Project Response Status: {response.status_code}")
        print(f"Response body: {response.text}")
        
        if response.status_code == 201:
            print("Project created successfully!")
        else:
            print("Project creation failed!")
    except Exception as e:
        print(f"Project creation error: {e}")

def test_get_projects(token):
    """Test get projects endpoint"""
    if not token:
        print("No token available, skipping get projects test")
        return
    
    headers = {
        'Authorization': f'Bearer {token}',
        'Content-Type': 'application/json'
    }
    
    try:
        response = requests.get(f"{BASE_URL}/admin/projects", 
                              headers=headers)
        print(f"Get Projects Response Status: {response.status_code}")
        text = response.text
        print(f"Response body: {text[:200]}...")  # First 200 chars
    except Exception as e:
        print(f"Get projects error: {e}")

def main():
    print("Testing API endpoints...")
    
    # Test login
    token = test_login()
    
    # Test get projects
    test_get_projects(token)
    
    # Test create project  
    test_create_project(token)

if __name__ == "__main__":
    main()
