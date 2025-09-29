"""
Database connection test script for DataCol Platform
Run this to verify MongoDB connection and initialize the database
"""
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from app.core.config import settings
from app.core.database import init_db
from app.schemas.user import User, UserRole
from app.core.security import get_password_hash


async def test_db_connection():
    """Test MongoDB connection"""
    try:
        client = AsyncIOMotorClient(settings.MONGODB_URL)
        # Test the connection
        await client.admin.command('ping')
        print("✅ MongoDB connection successful!")
        
        # List databases
        db_list = await client.list_database_names()
        print(f"📊 Available databases: {db_list}")
        
        return True
    except Exception as e:
        print(f"❌ MongoDB connection failed: {e}")
        return False


async def initialize_database():
    """Initialize database with Beanie models"""
    try:
        await init_db()
        print("✅ Database models initialized successfully!")
        return True
    except Exception as e:
        print(f"❌ Database initialization failed: {e}")
        return False


async def create_test_admin():
    """Create a test admin user"""
    try:
        # Check if admin already exists
        admin = await User.find_one(User.username == "admin")
        if admin:
            print("ℹ️  Admin user already exists")
            return admin
        
        # Create admin user
        admin_user = User(
            fname="Admin",
            lname="User",
            username="admin",
            email="admin@datcol.com",
            password_hash=get_password_hash("admin123"),
            role=[UserRole.ADMIN],
            is_active=True,
            is_verified=True
        )
        
        await admin_user.insert()
        print("✅ Test admin user created successfully!")
        print("   Username: admin")
        print("   Password: admin123")
        print("   Email: admin@datcol.com")
        
        return admin_user
    except Exception as e:
        print(f"❌ Failed to create admin user: {e}")
        return None


async def test_crud_operations():
    """Test basic CRUD operations"""
    try:
        # Count users
        user_count = await User.count()
        print(f"📊 Total users in database: {user_count}")
        
        # Test user lookup
        admin = await User.find_one(User.username == "admin")
        if admin:
            print(f"✅ Found user: {admin.username} ({admin.email})")
        
        return True
    except Exception as e:
        print(f"❌ CRUD operations failed: {e}")
        return False


async def main():
    """Main test function"""
    print("🔍 Testing DataCol Platform Database Setup")
    print("=" * 50)
    
    # Test 1: Database connection
    print("\n1. Testing MongoDB connection...")
    if not await test_db_connection():
        return
    
    # Test 2: Initialize database models
    print("\n2. Initializing database models...")
    if not await initialize_database():
        return
    
    # Test 3: Create test admin user
    print("\n3. Creating test admin user...")
    await create_test_admin()
    
    # Test 4: Test CRUD operations
    print("\n4. Testing CRUD operations...")
    await test_crud_operations()
    
    print("\n" + "=" * 50)
    print("🎉 Database setup completed successfully!")
    print("🚀 You can now start the FastAPI server and test the APIs")


if __name__ == "__main__":
    asyncio.run(main())
