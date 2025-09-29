import asyncio
import requests
import json

async def create_text_annotation_project():
    """Create a simple text annotation project for testing"""
    
    # First, login as admin to get the token
    login_data = {
        'username': 'admin',
        'password': 'testpass123'
    }
    
    print("Logging in as admin...")
    response = requests.post(
        'http://localhost:8000/api/v1/auth/login',
        data=login_data
    )
    
    if response.status_code != 200:
        print("❌ Login failed!")
        return
    
    auth_data = response.json()
    token = auth_data['access_token']
    headers = {'Authorization': f'Bearer {token}'}
    
    print("✅ Login successful!")
    
    # Create a text annotation project
    project_data = {
        "name": "Text Sentiment Analysis Project",
        "description": "Analyze sentiment of customer feedback texts",
        "data_type": "text",
        "status": "active",
        "visibility": "private",
        "annotation_requirements": [
            {
                "type": "sentiment_analysis",
                "label_set": ["positive", "negative", "neutral"],
                "required": True,
                "instructions": "Please analyze the sentiment of the given text and select the appropriate label.",
                "examples": [
                    {
                        "text": "I love this product!",
                        "label": "positive"
                    },
                    {
                        "text": "This is terrible service.",
                        "label": "negative"
                    },
                    {
                        "text": "The product is okay, nothing special.",
                        "label": "neutral"
                    }
                ]
            }
        ],
        "quality_control": {
            "consensus_threshold": 0.7,
            "min_annotations_per_item": 2,
            "gold_standard_percentage": 10,
            "inter_annotator_agreement_threshold": 0.8
        },
        "team_config": {
            "max_annotators": 5,
            "max_validators": 2,
            "required_experience_level": "beginner",
            "auto_assignment": True
        },
        "deadline": "2025-12-31T23:59:59",
        "budget": 1000.0,
        "tags": ["sentiment", "text", "customer-feedback"]
    }
    
    print("Creating text annotation project...")
    response = requests.post(
        'http://localhost:8000/api/v1/projects/',
        json=project_data,
        headers=headers
    )
    
    if response.status_code == 201:
        result = response.json()
        project_id = result.get('project', {}).get('id')
        print(f"✅ Project created successfully!")
        print(f"Project ID: {project_id}")
        print(f"Project Name: {result.get('project', {}).get('name')}")
        
        # Add some sample text data
        if project_id:
            await add_sample_texts(project_id, headers)
        
        return project_id
    else:
        print(f"❌ Project creation failed!")
        print(f"Status: {response.status_code}")
        try:
            error = response.json()
            print(f"Error: {error}")
        except:
            print(f"Response: {response.text}")
        return None

async def add_sample_texts(project_id, headers):
    """Add sample texts for annotation"""
    sample_texts = [
        {
            "sample_id": "text_001",
            "data_type": "text",
            "content": {
                "text": "I absolutely love this new smartphone! The camera quality is amazing and the battery lasts all day.",
                "source": "product_review"
            },
            "metadata": {
                "product": "smartphone",
                "rating": 5,
                "reviewer_age": "25-34"
            }
        },
        {
            "sample_id": "text_002", 
            "data_type": "text",
            "content": {
                "text": "The service at this restaurant was really disappointing. The food took forever to arrive and was cold.",
                "source": "restaurant_review"
            },
            "metadata": {
                "restaurant": "italian_place",
                "rating": 2,
                "review_date": "2025-09-01"
            }
        },
        {
            "sample_id": "text_003",
            "data_type": "text", 
            "content": {
                "text": "The product is decent. It works as expected but nothing special about it. Fair for the price.",
                "source": "product_review"
            },
            "metadata": {
                "product": "headphones",
                "rating": 3,
                "price_range": "mid"
            }
        },
        {
            "sample_id": "text_004",
            "data_type": "text",
            "content": {
                "text": "Excellent customer support! They resolved my issue quickly and were very professional.",
                "source": "support_feedback"
            },
            "metadata": {
                "support_channel": "live_chat",
                "resolution_time": "15_minutes"
            }
        },
        {
            "sample_id": "text_005",
            "data_type": "text",
            "content": {
                "text": "I'm not sure how I feel about this update. Some features are better but others seem worse.",
                "source": "software_feedback"  
            },
            "metadata": {
                "software": "mobile_app",
                "version": "2.1.0"
            }
        }
    ]
    
    print(f"Adding {len(sample_texts)} sample texts to project...")
    
    for sample in sample_texts:
        response = requests.post(
            f'http://localhost:8000/api/v1/projects/{project_id}/data',
            json=sample,
            headers=headers
        )
        
        if response.status_code in [200, 201]:
            print(f"✅ Added sample: {sample['sample_id']}")
        else:
            print(f"❌ Failed to add sample: {sample['sample_id']}")
            print(f"Status: {response.status_code}")

if __name__ == "__main__":
    print("Setting up Text Annotation Project...")
    print("=" * 50)
    
    asyncio.run(create_text_annotation_project())
