#!/usr/bin/env python3
"""
Clean up old task data - convert username strings to ObjectIds
"""
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from bson import ObjectId

async def cleanup_task_assignments():
    """Clean up old task assignments with username strings"""
    try:
        # Connect to MongoDB
        client = AsyncIOMotorClient("mongodb://localhost:27017")
        db = client["datcol_platform"]
        
        # Get collections
        tasks_collection = db["Task"]
        users_collection = db["User"]
        
        # Create username to ObjectId mapping
        users = await users_collection.find({}).to_list(None)
        username_to_id = {}
        for user in users:
            username_to_id[user.get("username", "")] = str(user["_id"])
        
        print("Username to ID mapping:")
        for username, user_id in username_to_id.items():
            print(f"  {username} -> {user_id}")
        
        # Find tasks with string assigned_to values
        tasks = await tasks_collection.find({}).to_list(None)
        updates_made = 0
        
        print(f"\nChecking {len(tasks)} tasks for cleanup...")
        
        for task in tasks:
            assigned_to = task.get("assigned_to")
            if isinstance(assigned_to, str) and assigned_to in username_to_id:
                # Update with ObjectId
                new_assigned_to = username_to_id[assigned_to]
                
                result = await tasks_collection.update_one(
                    {"_id": task["_id"]},
                    {"$set": {"assigned_to": new_assigned_to}}
                )
                
                if result.modified_count > 0:
                    print(f"  ✅ Updated task '{task.get('title', 'Unknown')}': {assigned_to} -> {new_assigned_to}")
                    updates_made += 1
            elif isinstance(assigned_to, list):
                # Convert list to single string if needed
                if assigned_to and assigned_to[0] in username_to_id:
                    new_assigned_to = username_to_id[assigned_to[0]]
                    
                    result = await tasks_collection.update_one(
                        {"_id": task["_id"]},
                        {"$set": {"assigned_to": new_assigned_to}}
                    )
                    
                    if result.modified_count > 0:
                        print(f"  ✅ Updated task '{task.get('title', 'Unknown')}': {assigned_to} -> {new_assigned_to}")
                        updates_made += 1
        
        print(f"\n🎉 Cleanup completed! Made {updates_made} updates.")
        
        client.close()
        
    except Exception as e:
        print(f"Error during cleanup: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(cleanup_task_assignments())
