import asyncio
from app.schemas.user import User
from app.core.database import init_db

async def check_users():
    await init_db()
    users = await User.find_all().to_list()
    for user in users:
        print(f'User: {user.username}, Role: {user.role}, Active: {user.is_active}')

if __name__ == "__main__":
    asyncio.run(check_users())
