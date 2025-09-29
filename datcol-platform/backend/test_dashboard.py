import asyncio
from app.core.database import init_db
from app.api.admin import get_available_annotators_with_filters

async def test_dashboard():
    await init_db()
    
    print('Testing get_available_annotators_with_filters...')
    annotators = await get_available_annotators_with_filters([], [], [])
    
    for annotator in annotators:
        print(f'User: {annotator["username"]} (ID: {annotator["id"]})')
        print(f'  Current tasks: {annotator["current_tasks"]}')
        print(f'  Role: {annotator["role"]}') 
        print(f'  Availability: {annotator["availability"]}')
        print()

if __name__ == "__main__":
    asyncio.run(test_dashboard())
