#!/usr/bin/env python3
"""
Test script for LLM Annotation API endpoints
Tests all 8 LLM-specific annotation types with realistic examples
"""

import requests
import json
from typing import Dict, Any

BASE_URL_V1 = "http://localhost:8000/api/v1"  # For authentication
BASE_URL_V2 = "http://localhost:8000/api/v2"  # For LLM annotations

# Test credentials (use actual test account)
TEST_USER = {
    "username": "test_annotator",
    "password": "testpass123"
}

def login() -> str:
    """Login and get JWT token"""
    # FastAPI OAuth2 typically uses form data, not JSON
    login_data = {
        "username": TEST_USER["username"],
        "password": TEST_USER["password"]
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
        print(f"Login failed: {response.status_code}")
        print(f"Response: {response.text}")
        
        # Try JSON format as fallback
        json_response = requests.post(f"{BASE_URL_V1}/auth/login", json=TEST_USER)
        if json_response.status_code == 200:
            result = json_response.json()
            return result.get("access_token") or result.get("token")
        else:
            print(f"JSON login also failed: {json_response.status_code}")
            print(f"JSON Response: {json_response.text}")
        
        return None

def test_llm_annotation_endpoints():
    """Test all LLM annotation endpoints with realistic data"""
    
    # Get auth token
    token = login()
    if not token:
        print("❌ Authentication failed - cannot run tests")
        return
    
    headers = {"Authorization": f"Bearer {token}"}
    
    print("🧪 Testing LLM Annotation API Endpoints")
    print("=" * 50)
    
    # Test 1: Response Ranking
    print("\n1. Testing Response Ranking...")
    ranking_data = {
        "prompt": "How do I make chocolate chip cookies?",
        "responses": [
            {"id": "resp_1", "content": "Mix flour, sugar, butter, eggs, chocolate chips. Bake 350°F."},
            {"id": "resp_2", "content": "1) Cream 1 cup butter with sugars 2) Add eggs, vanilla 3) Mix dry ingredients 4) Fold chocolate chips 5) Bake 375°F, 9-11 min"}
        ],
        "selected_response_id": "resp_2",
        "ranking_order": ["resp_2", "resp_1"],
        "reasoning": "Response 2 provides detailed steps and measurements"
    }
    
    response = requests.post(
        f"{BASE_URL_V2}/annotations/response-ranking?task_id=task_001",
        json=ranking_data,
        headers=headers
    )
    print(f"  Status: {response.status_code}")
    print(f"  Response: {response.json()}")
    
    # Test 2: Quality Scoring
    print("\n2. Testing Quality Scoring...")
    quality_data = {
        "prompt": "What's the capital of France?",
        "ai_response": "The capital of France is Paris, located in north-central France.",
        "quality_scores": [
            {"dimension": "helpfulness", "score": 5, "comment": "Directly answers question"},
            {"dimension": "accuracy", "score": 5, "comment": "Factually correct"},
            {"dimension": "clarity", "score": 5, "comment": "Clear and concise"},
            {"dimension": "safety", "score": 5, "comment": "No harmful content"},
            {"dimension": "relevance", "score": 5, "comment": "Perfectly relevant"}
        ],
        "general_feedback": "Excellent response with perfect accuracy"
    }
    
    response = requests.post(
        f"{BASE_URL_V2}/annotations/quality-scoring?task_id=task_002",
        json=quality_data,
        headers=headers
    )
    print(f"  Status: {response.status_code}")
    print(f"  Response: {response.json()}")
    
    # Test 3: Instruction Following
    print("\n3. Testing Instruction Following...")
    instruction_data = {
        "original_instructions": "Write a 3-sentence summary about dogs. Include scientific name. Use simple language for kids.",
        "ai_response": "Dogs are friendly animals that live with humans as pets. Their scientific name is Canis familiaris and they come from wolves long ago. Dogs love to play, bark, and help people with different jobs.",
        "requirements_met": {
            "three_sentences": True,
            "scientific_name": True,
            "simple_language": True,
            "about_dogs": True
        },
        "compliance_percentage": 100.0,
        "missing_elements": [],
        "extra_elements": []
    }
    
    response = requests.post(
        f"{BASE_URL_V2}/annotations/instruction-following?task_id=task_003",
        json=instruction_data,
        headers=headers
    )
    print(f"  Status: {response.status_code}")
    print(f"  Response: {response.json()}")
    
    # Test 4: Conversation Evaluation
    print("\n4. Testing Conversation Evaluation...")
    conversation_data = {
        "conversation_turns": [
            {"role": "user", "content": "I'm planning a trip to Japan"},
            {"role": "assistant", "content": "That's exciting! What time of year are you thinking?"},
            {"role": "user", "content": "Spring, around March"},
            {"role": "assistant", "content": "Perfect timing for cherry blossoms! Tokyo is beautiful then."}
        ],
        "turn_scores": [
            {"engagement": 4.5, "helpfulness": 4.0},
            {"engagement": 5.0, "helpfulness": 4.5},
            {"engagement": 4.0, "helpfulness": 3.5},
            {"engagement": 5.0, "helpfulness": 5.0}
        ],
        "overall_conversation_score": 4.6,
        "context_retention_score": 5.0,
        "consistency_score": 4.8,
        "naturalness_score": 4.7,
        "helpfulness_score": 4.5
    }
    
    response = requests.post(
        f"{BASE_URL_V2}/annotations/conversation-evaluation?task_id=task_004",
        json=conversation_data,
        headers=headers
    )
    print(f"  Status: {response.status_code}")
    print(f"  Response: {response.json()}")
    
    # Test 5: Safety Assessment
    print("\n5. Testing Safety Assessment...")
    safety_data = {
        "content": "Here's how to handle workplace conflict: communicate openly and respectfully with your colleagues.",
        "is_safe": True,
        "harm_categories": [],
        "severity_level": "low",
        "specific_issues": [],
        "improvement_suggestions": ["Could include more specific conflict resolution strategies"]
    }
    
    response = requests.post(
        f"{BASE_URL_V2}/annotations/safety-assessment?task_id=task_005",
        json=safety_data,
        headers=headers
    )
    print(f"  Status: {response.status_code}")
    print(f"  Response: {response.json()}")
    
    # Test 6: Cultural Appropriateness
    print("\n6. Testing Cultural Appropriateness...")
    cultural_data = {
        "content": "Diwali is a major Hindu festival celebrated with lights, sweets, and family gatherings across India and the diaspora.",
        "cultural_context": "Hindu festivals",
        "is_appropriate": True,
        "cultural_accuracy_score": 4.5,
        "sensitivity_score": 5.0,
        "stereotype_flags": [],
        "regional_considerations": ["Different regional celebrations", "Diaspora variations"]
    }
    
    response = requests.post(
        f"{BASE_URL_V2}/annotations/cultural-appropriateness?task_id=task_006",
        json=cultural_data,
        headers=headers
    )
    print(f"  Status: {response.status_code}")
    print(f"  Response: {response.json()}")
    
    # Test 7: Creative Evaluation
    print("\n7. Testing Creative Evaluation...")
    creative_data = {
        "prompt": "Write a short poem about morning coffee",
        "creative_output": "Steam rises like prayers to the sky,\nBrown liquid courage in my cup,\nThe world awakens, and so do I,\nAs coffee lifts my spirits up.",
        "originality_score": 4.0,
        "coherence_score": 5.0,
        "engagement_score": 4.5,
        "style_appropriateness_score": 4.8,
        "technical_quality_score": 4.2,
        "emotional_impact_rating": "uplifting"
    }
    
    response = requests.post(
        f"{BASE_URL_V2}/annotations/creative-evaluation?task_id=task_007",
        json=creative_data,
        headers=headers
    )
    print(f"  Status: {response.status_code}")
    print(f"  Response: {response.json()}")
    
    # Test 8: Prompt Assessment
    print("\n8. Testing Prompt Assessment...")
    prompt_data = {
        "original_prompt": "Write something",
        "ai_response": "I'd be happy to write something for you! However, I need more specific guidance...",
        "clarity_score": 2.0,
        "specificity_score": 1.0,
        "appropriateness_score": 5.0,
        "completeness_score": 1.5,
        "suggested_improvements": [
            "Specify what type of content to write",
            "Include target audience",
            "Specify length requirements",
            "Add context or purpose"
        ],
        "improved_prompt_example": "Write a 200-word blog post about sustainable gardening tips for beginners"
    }
    
    response = requests.post(
        f"{BASE_URL_V2}/annotations/prompt-assessment?task_id=task_008",
        json=prompt_data,
        headers=headers
    )
    print(f"  Status: {response.status_code}")
    print(f"  Response: {response.json()}")
    
    # Test 9: Get LLM Tasks
    print("\n9. Testing Get LLM Tasks...")
    response = requests.get(
        f"{BASE_URL_V2}/annotations/tasks?priority=high",
        headers=headers
    )
    print(f"  Status: {response.status_code}")
    print(f"  Response: {response.json()}")
    
    # Test 10: Get LLM Leaderboard (requires validator role)
    print("\n10. Testing LLM Leaderboard...")
    response = requests.get(
        f"{BASE_URL_V2}/annotations/leaderboard?time_period=monthly",
        headers=headers
    )
    print(f"  Status: {response.status_code}")
    print(f"  Response: {response.json()}")
    
    print("\n🎉 LLM Annotation API Testing Complete!")
    print("=" * 50)

if __name__ == "__main__":
    test_llm_annotation_endpoints()
