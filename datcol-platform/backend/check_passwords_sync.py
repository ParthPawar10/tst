import pymongo
from passlib.context import CryptContext

# Initialize password context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify password against hash"""
    return pwd_context.verify(plain_password, hashed_password)

def check_user_passwords():
    try:
        # Connect to MongoDB using pymongo (sync)
        client = pymongo.MongoClient("mongodb://localhost:27017/")
        db = client["datcol_platform"]
        users_collection = db["User"]  # Capital U - this was the issue!
        
        print("Checking user passwords...")
        print("=" * 60)
        
        # Get all users
        users = list(users_collection.find())
        print(f"Found {len(users)} users")
        
        for user in users:
            username = user.get('username')
            stored_hash = user.get('password_hash')  # Changed from 'hashed_password' to 'password_hash'
            
            print(f"\nUser: {username}")
            if stored_hash:
                print(f"Stored hash: {stored_hash[:50]}...")
                
                # Test common passwords
                test_passwords = ["password", "123456", "admin", username, "testpass"]
                
                password_found = False
                for test_pwd in test_passwords:
                    try:
                        if verify_password(test_pwd, stored_hash):
                            print(f"✅ Password '{test_pwd}' works for {username}")
                            password_found = True
                            break
                    except Exception as e:
                        print(f"Error testing password '{test_pwd}': {e}")
                
                if not password_found:
                    print(f"❌ None of the test passwords work for {username}")
            else:
                print("No hashed_password field found!")
        
        client.close()
        
    except Exception as e:
        print(f"Error connecting to database: {e}")

if __name__ == "__main__":
    check_user_passwords()
