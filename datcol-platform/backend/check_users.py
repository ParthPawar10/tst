import asyncio
import sys
sys.path.append('.')

from app.core.database import init_db
from app.schemas.user import User

async def check_users():
    """Check existing users and their roles"""
    await init_db()
    
    users = await User.find_all().to_list()
    
    print(f"Total users: {len(users)}")
    print("\nUser details:")
    print("-" * 60)
    
    for user in users:
        print(f"ID: {user.id}")
        print(f"Username: {user.username}")
        print(f"Email: {user.email}")
        print(f"Name: {user.fname} {user.lname}")
        print(f"Role: {user.role}")
        print(f"Is Active: {user.is_active}")
        print(f"Created: {user.created_at}")
        print(f"Last Login: {user.last_login}")
        print("-" * 60)

if __name__ == "__main__":
    asyncio.run(check_users())
