import asyncio
from app.core.database import init_db
from app.schemas.task import Task

async def fix_task_status():
    await init_db()
    
    tasks = await Task.find({
        'assigned_to': {'$exists': True, '$ne': None, '$ne': ''}
    }).to_list()
    
    print(f'Found {len(tasks)} assigned tasks:')
    for task in tasks:
        print(f'Task {task.id}: assigned_to="{task.assigned_to}", status="{task.status}"')
        
    # Update all assigned tasks to have correct status
    updated_count = 0
    for task in tasks:
        if task.status != 'assigned':
            print(f'Updating task {task.id} status from "{task.status}" to "assigned"')
            await task.update({'$set': {'status': 'assigned'}})
            updated_count += 1
    
    print(f'Updated {updated_count} tasks to have correct status!')

if __name__ == "__main__":
    asyncio.run(fix_task_status())
