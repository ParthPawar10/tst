import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from passlib.context import CryptContext
from app.core.config import settings

# Initialize password context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

async def create_test_users_with_known_passwords():
    # Connect to MongoDB
    client = AsyncIOMotorClient(settings.MONGODB_URL)
    db = client[settings.DATABASE_NAME]
    users_collection = db["User"]
    
    # Test password
    test_password = "testpass123"
    hashed_password = pwd_context.hash(test_password)
    
    print(f"Creating test users with password: {test_password}")
    print(f"Hashed password: {hashed_password[:50]}...")
    
    # Update existing test users with known password
    users_to_update = [
        {"username": "test_annotator", "role": ["annotator"]},
        {"username": "test_validator", "role": ["validator"]},
        {"username": "admin", "role": ["admin"]}
    ]
    
    for user_info in users_to_update:
        result = await users_collection.update_one(
            {"username": user_info["username"]},
            {"$set": {"password_hash": hashed_password}}
        )
        if result.modified_count > 0:
            print(f"✅ Updated password for {user_info['username']}")
        else:
            print(f"❌ Failed to update password for {user_info['username']}")
    
    print(f"\nNow you can login with:")
    print(f"Username: test_annotator, Password: {test_password}")
    print(f"Username: test_validator, Password: {test_password}")
    print(f"Username: admin, Password: {test_password}")
    
    client.close()

if __name__ == "__main__":
    asyncio.run(create_test_users_with_known_passwords())
