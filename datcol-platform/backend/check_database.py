import pymongo
from pprint import pprint

def check_database():
    try:
        # Connect to MongoDB
        client = pymongo.MongoClient("mongodb://localhost:27017/")
        
        # List all databases
        print("Available databases:")
        for db_name in client.list_database_names():
            print(f"  - {db_name}")
        
        print(f"\nChecking database: datcol_platform")
        db = client["datcol_platform"]
        
        # List all collections
        print("Available collections:")
        collections = db.list_collection_names()
        for collection_name in collections:
            collection = db[collection_name]
            count = collection.count_documents({})
            print(f"  - {collection_name}: {count} documents")
        
        # Check if users collection exists and get a sample
        if "User" in collections:  # Changed from "users" to "User"
            users_collection = db["User"]
            print(f"\nUser collection details:")
            
            # Get all users and show their structure
            all_users = list(users_collection.find())
            for i, user in enumerate(all_users):
                print(f"\nUser {i+1} ({user.get('username', 'unknown')}):")
                print("Fields present:")
                for key, value in user.items():
                    if key == '_id':
                        print(f"  - {key}: {value}")
                    elif 'password' in key.lower():
                        print(f"  - {key}: <password field: {len(str(value))} chars>")
                    else:
                        print(f"  - {key}: {value}")
        
        client.close()
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    check_database()
