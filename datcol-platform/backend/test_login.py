import requests
import json

# Test login for annotator
def test_login(username, password, role_name):
    print(f"\n=== Testing login for {role_name}: {username} ===")
    
    # Prepare form data
    login_data = {
        'username': username,
        'password': password
    }
    
    try:
        # Test login
        response = requests.post(
            'http://localhost:8000/api/v1/auth/login',
            data=login_data
        )
        
        print(f"Status Code: {response.status_code}")
        print(f"Response Headers: {dict(response.headers)}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Login successful!")
            print(f"Token Type: {data.get('token_type')}")
            print(f"User: {data.get('user', {}).get('username')}")
            print(f"User Role: {data.get('user', {}).get('role')}")
            return True
        else:
            print(f"❌ Login failed!")
            try:
                error_data = response.json()
                print(f"Error: {error_data}")
            except:
                print(f"Response text: {response.text}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("❌ Could not connect to server. Is the backend running?")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    print("Testing user logins with known password: testpass123")
    
    # Test annotator login
    test_login("test_annotator", "testpass123", "Annotator")
    
    # Test validator login  
    test_login("test_validator", "testpass123", "Validator")
    
    # Test admin login for comparison
    test_login("admin", "testpass123", "Admin")
