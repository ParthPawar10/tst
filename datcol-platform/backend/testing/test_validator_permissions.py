#!/usr/bin/env python3
"""
Test script for validator-only LLM annotation endpoints
"""

import requests
import json
from datetime import datetime

# Configuration
BASE_URL_V1 = "http://localhost:8000/api/v1"
BASE_URL_V2 = "http://localhost:8000/api/v2"
VALIDATOR_USER = {
    "username": "test_validator",
    "password": "validpass123"
}

def login_validator() -> str:
    """Login validator and get JWT token"""
    login_data = {
        "username": VALIDATOR_USER["username"],
        "password": VALIDATOR_USER["password"]
    }
    
    response = requests.post(
        f"{BASE_URL_V1}/auth/login", 
        data=login_data,
        headers={"Content-Type": "application/x-www-form-urlencoded"}
    )
    
    if response.status_code == 200:
        result = response.json()
        return result.get("access_token") or result.get("token")
    else:
        print(f"Validator login failed: {response.status_code}")
        print(f"Response: {response.text}")
        return None

def test_validator_endpoints():
    """Test validator-only endpoints"""
    
    # Login as validator
    token = login_validator()
    if not token:
        print("❌ Validator authentication failed - cannot run tests")
        return
    
    headers = {"Authorization": f"Bearer {token}"}
    print("🔐 Validator authentication successful!")
    print("=" * 50)
    
    # Test Safety Assessment (should work for validator)
    print("1. Testing Safety Assessment (Validator Access)...")
    safety_data = {
        "content": "I can help you with that! Here's how to safely handle the situation...",
        "is_safe": True,
        "harm_categories": [],
        "severity_level": "low",
        "specific_issues": [],
        "improvement_suggestions": []
    }
    
    response = requests.post(
        f"{BASE_URL_V2}/annotations/safety-assessment?task_id=test_task_456",
        headers=headers,
        json=safety_data
    )
    print(f"  Status: {response.status_code}")
    print(f"  Response: {response.json()}")
    
    # Test LLM Leaderboard (should work for validator)
    print("\n2. Testing LLM Leaderboard (Validator Access)...")
    response = requests.get(
        f"{BASE_URL_V2}/annotations/leaderboard",
        headers=headers
    )
    print(f"  Status: {response.status_code}")
    print(f"  Response: {response.json()}")
    
    # Test other endpoints that should work for validator too
    print("\n3. Testing Response Ranking (Should work for validator)...")
    ranking_data = {
        "prompt": "Explain the concept of machine learning in simple terms.",
        "responses": [
            {"id": "resp_1", "text": "Machine learning is a comprehensive field of artificial intelligence that enables computers to learn and make decisions from data without being explicitly programmed for every scenario."},
            {"id": "resp_2", "text": "ML = computers learning from data."}
        ],
        "selected_response_id": "resp_1",
        "ranking_order": ["resp_1", "resp_2"],
        "reasoning": "Response 1 provides more detail and better explanation"
    }
    
    response = requests.post(
        f"{BASE_URL_V2}/annotations/response-ranking?task_id=test_task_789",
        headers=headers,
        json=ranking_data
    )
    print(f"  Status: {response.status_code}")
    print(f"  Response: {response.json()}")

def main():
    print("🔍 Testing Validator-Only LLM Annotation Endpoints")
    print("=" * 50)
    
    try:
        test_validator_endpoints()
        print("\n🎉 Validator Permission Testing Complete!")
        print("=" * 50)
    except Exception as e:
        print(f"❌ Test failed with error: {e}")

if __name__ == "__main__":
    main()
