import asyncio
import pymongo
from datetime import datetime
from bson import ObjectId

async def add_text_samples_directly():
    """Add sample texts directly to database"""
    
    # Connect to MongoDB
    client = pymongo.MongoClient("mongodb://localhost:27017/")
    db = client["datcol_platform"]
    
    # Get the project ID from the last created project
    projects_collection = db["Project"]
    project = projects_collection.find_one(
        {"name": "Text Sentiment Analysis Project"},
        sort=[("created_at", -1)]
    )
    
    if not project:
        print("❌ Project not found!")
        return
    
    project_id = str(project["_id"])
    print(f"Found project: {project['name']} (ID: {project_id})")
    
    # Sample texts data
    sample_texts = [
        {
            "_id": ObjectId(),
            "project_id": project_id,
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
            },
            "is_processed": True,
            "processing_status": "completed",
            "processing_errors": [],
            "assigned_to": [],
            "assignment_history": [],
            "gold_standard": False,
            "difficulty_level": 2,
            "expected_time": 5,
            "annotation_count": 0,
            "validation_count": 0,
            "consensus_reached": False,
            "final_annotation": None,
            "created_at": datetime.utcnow(),
            "last_updated": datetime.utcnow()
        },
        {
            "_id": ObjectId(),
            "project_id": project_id,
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
            },
            "is_processed": True,
            "processing_status": "completed",
            "processing_errors": [],
            "assigned_to": [],
            "assignment_history": [],
            "gold_standard": False,
            "difficulty_level": 3,
            "expected_time": 5,
            "annotation_count": 0,
            "validation_count": 0,
            "consensus_reached": False,
            "final_annotation": None,
            "created_at": datetime.utcnow(),
            "last_updated": datetime.utcnow()
        },
        {
            "_id": ObjectId(),
            "project_id": project_id,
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
            },
            "is_processed": True,
            "processing_status": "completed",
            "processing_errors": [],
            "assigned_to": [],
            "assignment_history": [],
            "gold_standard": True,  # Make this a gold standard
            "difficulty_level": 4,
            "expected_time": 7,
            "annotation_count": 0,
            "validation_count": 0,
            "consensus_reached": False,
            "final_annotation": {
                "sentiment": "neutral",
                "confidence": 0.95,
                "reasoning": "Mixed positive and negative aspects, overall neutral tone"
            },
            "created_at": datetime.utcnow(),
            "last_updated": datetime.utcnow()
        },
        {
            "_id": ObjectId(),
            "project_id": project_id,
            "sample_id": "text_004",
            "data_type": "text",
            "content": {
                "text": "Excellent customer support! They resolved my issue quickly and were very professional.",
                "source": "support_feedback"
            },
            "metadata": {
                "support_channel": "live_chat",
                "resolution_time": "15_minutes"
            },
            "is_processed": True,
            "processing_status": "completed",
            "processing_errors": [],
            "assigned_to": [],
            "assignment_history": [],
            "gold_standard": False,
            "difficulty_level": 1,
            "expected_time": 3,
            "annotation_count": 0,
            "validation_count": 0,
            "consensus_reached": False,
            "final_annotation": None,
            "created_at": datetime.utcnow(),
            "last_updated": datetime.utcnow()
        },
        {
            "_id": ObjectId(),
            "project_id": project_id,
            "sample_id": "text_005",
            "data_type": "text",
            "content": {
                "text": "I'm not sure how I feel about this update. Some features are better but others seem worse.",
                "source": "software_feedback"  
            },
            "metadata": {
                "software": "mobile_app",
                "version": "2.1.0"
            },
            "is_processed": True,
            "processing_status": "completed",
            "processing_errors": [],
            "assigned_to": [],
            "assignment_history": [],
            "gold_standard": False,
            "difficulty_level": 5,
            "expected_time": 8,
            "annotation_count": 0,
            "validation_count": 0,
            "consensus_reached": False,
            "final_annotation": None,
            "created_at": datetime.utcnow(),
            "last_updated": datetime.utcnow()
        }
    ]
    
    # Insert samples into DataSample collection
    data_samples_collection = db["DataSample"]
    
    print(f"Adding {len(sample_texts)} text samples...")
    
    try:
        result = data_samples_collection.insert_many(sample_texts)
        print(f"✅ Successfully added {len(result.inserted_ids)} text samples!")
        
        # Update project stats
        project_stats_collection = db["ProjectStats"]
        
        # Create or update project stats
        project_stats_collection.update_one(
            {"project_id": project_id},
            {
                "$set": {
                    "total_samples": len(sample_texts),
                    "annotated_samples": 0,
                    "validated_samples": 0,
                    "completion_rate": 0.0,
                    "data_type_breakdown": {"text": len(sample_texts)},
                    "annotation_type_breakdown": {"sentiment_analysis": len(sample_texts)},
                    "last_updated": datetime.utcnow()
                }
            },
            upsert=True
        )
        print("✅ Updated project statistics!")
        
        # List the samples for verification
        print("\nCreated samples:")
        for i, sample in enumerate(sample_texts, 1):
            text_preview = sample["content"]["text"][:50] + "..." if len(sample["content"]["text"]) > 50 else sample["content"]["text"]
            print(f"{i}. {sample['sample_id']}: {text_preview}")
        
    except Exception as e:
        print(f"❌ Error adding samples: {e}")
    
    client.close()

if __name__ == "__main__":
    print("Adding Text Samples to Project...")
    print("=" * 40)
    asyncio.run(add_text_samples_directly())
