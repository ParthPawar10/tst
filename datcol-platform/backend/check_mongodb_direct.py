#!/usr/bin/env python3
"""
Direct MongoDB check for tasks
"""
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient

async def check_mongodb_directly():
    """Check MongoDB directly for tasks"""
    try:
        # Connect to MongoDB
        client = AsyncIOMotorClient("mongodb://localhost:27017")
        
        # List all databases
        db_list = await client.list_database_names()
        print(f"Available databases: {db_list}")
        
        # Check if datcol_platform exists
        if "datcol_platform" in db_list:
            print("✅ datcol_platform database exists")
        else:
            print("❌ datcol_platform database not found")
            return
        
        db = client["datcol_platform"]
        
        # List all collections
        collections = await db.list_collection_names()
        print(f"Collections in datcol_platform: {collections}")
        
        # Check tasks collection (try both names)
        for collection_name in ["tasks", "Task"]:
            tasks_collection = db[collection_name]
            task_count = await tasks_collection.count_documents({})
            print(f"Total tasks in '{collection_name}' collection: {task_count}")
            
            if task_count > 0:
                # Show first few tasks
                tasks = await tasks_collection.find({}).limit(3).to_list(None)
                print(f"\nFirst few tasks from '{collection_name}':")
                for i, task in enumerate(tasks, 1):
                    print(f"{i}. Title: {task.get('title', 'No title')}")
                    print(f"   Status: {task.get('status', 'unknown')}")
                    print(f"   Assigned to: {task.get('assigned_to', 'None')}")
                    print(f"   Task ID: {task.get('task_id', 'unknown')}")
                    print()
        
        # Check projects
        for collection_name in ["projects", "Project"]:
            projects_collection = db[collection_name]
            project_count = await projects_collection.count_documents({})
            print(f"Total projects in '{collection_name}' collection: {project_count}")
            
            if project_count > 0:
                projects = await projects_collection.find({}).limit(2).to_list(None)
                print(f"\nFirst few projects from '{collection_name}':")
                for i, project in enumerate(projects, 1):
                    print(f"{i}. Name: {project.get('name', 'No name')} - ID: {project.get('_id')}")
        
        # Check users
        for collection_name in ["users", "User"]:
            users_collection = db[collection_name]
            user_count = await users_collection.count_documents({})
            print(f"Total users in '{collection_name}' collection: {user_count}")
            
            if user_count > 0:
                users = await users_collection.find({}).limit(3).to_list(None)
                print(f"\nFirst few users from '{collection_name}':")
                for i, user in enumerate(users, 1):
                    print(f"{i}. {user.get('fname', '')} {user.get('lname', '')} ({user.get('username', 'unknown')}) - ID: {user.get('_id')}")
        
        client.close()
        
    except Exception as e:
        print(f"Error connecting to MongoDB: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(check_mongodb_directly())
