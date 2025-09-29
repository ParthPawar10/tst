#!/usr/bin/env python3
"""
Check project data structure and data types
"""
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient

async def check_project_data():
    """Check what fields are actually stored in projects"""
    try:
        # Connect to MongoDB
        client = AsyncIOMotorClient("mongodb://localhost:27017")
        db = client["datcol_platform"]
        projects_collection = db["Project"]
        
        # Get all projects
        projects = await projects_collection.find({}).to_list(None)
        
        print(f"Found {len(projects)} projects:")
        print("="*60)
        
        for i, project in enumerate(projects, 1):
            print(f"\n{i}. Project: {project.get('name', 'Unknown')}")
            print(f"   ID: {project.get('_id')}")
            print(f"   Data Type: {project.get('data_type', 'NOT SET')}")
            print(f"   Target Languages: {project.get('target_languages', 'NOT SET')}")
            print(f"   Status: {project.get('status', 'NOT SET')}")
            print(f"   Description: {project.get('description', 'None')[:50]}...")
            
            # Show all fields for first project
            if i == 1:
                print(f"\n   All fields in first project:")
                for key, value in project.items():
                    if key not in ['_id', 'name', 'description']:
                        print(f"     {key}: {value}")
        
        client.close()
        
    except Exception as e:
        print(f"Error checking projects: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(check_project_data())
