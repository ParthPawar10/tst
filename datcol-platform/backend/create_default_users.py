import asyncio
from app.core.database import init_db
from app.schemas.user import User, UserRole
from app.core.security import get_password_hash

async def create_default_users():
    await init_db()
    users = [
        {
            "fname": "Admin",
            "lname": "User",
            "username": "admin",
            "email": "admin@datcol.com",
            "password_hash": get_password_hash("admin123"),
            "role": [UserRole.ADMIN],
            "bio": "System administrator"
        },
        {
            "fname": "Validator",
            "lname": "User",
            "username": "validator",
            "email": "validator@datcol.com",
            "password_hash": get_password_hash("validator123"),
            "role": [UserRole.VALIDATOR],
            "bio": "Data validator"
        },
        {
            "fname": "Annotator",
            "lname": "User",
            "username": "annotator",
            "email": "annotator@datcol.com",
            "password_hash": get_password_hash("annotator123"),
            "role": [UserRole.ANNOTATOR],
            "bio": "Data annotator"
        }
    ]
    for user_data in users:
        existing = await User.find_one(User.email == user_data["email"])
        if not existing:
            user = User(**user_data)
            await user.insert()
            print(f"Created user: {user.username} ({user.email}) with role {user.role}")
        else:
            print(f"User already exists: {user_data['email']}")

if __name__ == "__main__":
    asyncio.run(create_default_users())
