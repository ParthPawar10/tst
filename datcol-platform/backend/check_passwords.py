import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from app.core.config import settings
from app.core.security import verify_password

async def check_user_passwords():
    # Connect to MongoDB
    client = AsyncIOMotorClient(settings.MONGODB_URL)
    db = client[settings.DATABASE_NAME]
    users_collection = db["users"]
    
    print("Checking user passwords...")
    print("=" * 60)
    
    # Get all users
    users = await users_collection.find().to_list(None)
    
    for user in users:
        username = user.get('username')
        stored_hash = user.get('hashed_password')
        
        print(f"\nUser: {username}")
        print(f"Stored hash: {stored_hash[:50]}...")
        
        # Test common passwords
        test_passwords = ["password", "123456", "admin", username]
        
        for test_pwd in test_passwords:
            if verify_password(test_pwd, stored_hash):
                print(f"✅ Password '{test_pwd}' works for {username}")
                break
        else:
            print(f"❌ None of the test passwords work for {username}")
    
    client.close()

if __name__ == "__main__":
    asyncio.run(check_user_passwords())
