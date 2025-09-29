"""
API Testing Script for DataCol Platform
Tests all major endpoints with real database operations
"""
import asyncio
import httpx
import json


BASE_URL = "http://127.0.0.1:8000/api/v1"


class APITester:
    def __init__(self):
        self.client = None
        self.auth_token = None
        self.user_id = None
        self.project_id = None
    
    async def setup(self):
        """Setup HTTP client"""
        self.client = httpx.AsyncClient()
        print("🔧 HTTP Client initialized")
    
    async def cleanup(self):
        """Cleanup HTTP client"""
        if self.client:
            await self.client.aclose()
        print("✅ HTTP Client closed")
    
    async def test_health(self):
        """Test health endpoints"""
        print("\n📊 Testing Health Endpoints...")
        
        # Test main health endpoint
        response = await self.client.get(f"{BASE_URL}/health")
        assert response.status_code == 200
        print("✅ API Health Check passed")
        
        # Test root endpoint
        try:
            response = await self.client.get(BASE_URL)
            if response.status_code == 200:
                data = response.json()
                print(f"✅ API Root: {data.get('name', 'DataCol Platform API')}")
            else:
                print(f"⚠️  API Root returned {response.status_code}")
        except Exception as e:
            print(f"⚠️  API Root test failed: {e}")
    
    async def test_user_registration(self):
        """Test user registration"""
        print("\n👤 Testing User Registration...")
        
        user_data = {
            "fname": "Test",
            "lname": "User",
            "username": "testuser",
            "email": "test@example.com",
            "password": "testpass123",
            "bio": "Test user for API testing"
        }
        
        try:
            response = await self.client.post(
                f"{BASE_URL}/auth/register",
                json=user_data
            )
            
            if response.status_code == 201:
                data = response.json()
                self.auth_token = data["access_token"]
                self.user_id = data["user"]["id"]
                print(f"✅ User registered successfully: {data['user']['username']}")
                print(f"🔑 Auth token received: {self.auth_token[:20]}...")
            elif response.status_code == 400:
                print("ℹ️  User already exists, trying login...")
                await self.test_user_login()
            else:
                print(f"❌ Registration failed: {response.status_code} - {response.text}")
        except Exception as e:
            print(f"❌ Registration test failed: {e}")
            # Try login as fallback
            await self.test_user_login()
    
    async def test_user_login(self):
        """Test user login"""
        print("\n🔐 Testing User Login...")
        
        login_data = {
            "username": "testuser",
            "password": "testpass123"
        }
        
        try:
            response = await self.client.post(
                f"{BASE_URL}/auth/login",
                data=login_data  # OAuth2PasswordRequestForm expects form data
            )
            
            if response.status_code == 200:
                data = response.json()
                self.auth_token = data["access_token"]
                self.user_id = data["user"]["id"]
                print(f"✅ User logged in successfully: {data['user']['username']}")
                print(f"🔑 Auth token received: {self.auth_token[:20]}...")
            else:
                print(f"❌ Login failed: {response.status_code} - {response.text}")
        except Exception as e:
            print(f"❌ Login test failed: {e}")
    
    async def test_user_profile(self):
        """Test user profile endpoints"""
        print("\n👤 Testing User Profile...")
        
        if not self.auth_token:
            print("❌ No auth token available")
            return
        
        headers = {"Authorization": f"Bearer {self.auth_token}"}
        
        # Test get current user
        response = await self.client.get(f"{BASE_URL}/auth/me", headers=headers)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Current user: {data['username']} ({data['email']})")
        else:
            print(f"❌ Get current user failed: {response.status_code}")
        
        # Test get user profile
        response = await self.client.get(f"{BASE_URL}/users/profile", headers=headers)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ User profile: {data.get('fname', '')} {data.get('lname', '')}")
        else:
            print(f"❌ Get user profile failed: {response.status_code}")
    
    async def test_project_creation(self):
        """Test project creation"""
        print("\n📁 Testing Project Creation...")
        
        if not self.auth_token:
            print("❌ No auth token available")
            return
        
        headers = {"Authorization": f"Bearer {self.auth_token}"}
        
        project_data = {
            "name": "Test Project",
            "description": "A test project for API testing",
            "data_type": "text",
            "source_language": "en",
            "target_languages": ["es", "fr"],
            "tags": ["test", "api"],
            "category": "testing"
        }
        
        response = await self.client.post(
            f"{BASE_URL}/projects/",
            json=project_data,
            headers=headers
        )
        
        if response.status_code == 201:
            data = response.json()
            self.project_id = data["project"]["id"]
            print(f"✅ Project created: {data['project']['name']}")
            print(f"📝 Project ID: {self.project_id}")
        else:
            print(f"❌ Project creation failed: {response.status_code} - {response.text}")
    
    async def test_project_list(self):
        """Test project listing"""
        print("\n📋 Testing Project Listing...")
        
        if not self.auth_token:
            print("❌ No auth token available")
            return
        
        headers = {"Authorization": f"Bearer {self.auth_token}"}
        
        response = await self.client.get(f"{BASE_URL}/projects/", headers=headers)
        if response.status_code == 200:
            projects = response.json()
            print(f"✅ Found {len(projects)} projects")
            for project in projects[:3]:  # Show first 3
                print(f"   - {project.get('name', 'Unknown')} ({project.get('status', 'N/A')})")
        else:
            print(f"❌ Project listing failed: {response.status_code}")
    
    async def test_user_stats(self):
        """Test user statistics"""
        print("\n📊 Testing User Statistics...")
        
        if not self.auth_token:
            print("❌ No auth token available")
            return
        
        headers = {"Authorization": f"Bearer {self.auth_token}"}
        
        response = await self.client.get(f"{BASE_URL}/users/stats", headers=headers)
        if response.status_code == 200:
            stats = response.json()
            print(f"✅ User stats retrieved:")
            print(f"   - Total contributions: {stats.get('total_contributions', 0)}")
            print(f"   - Overall accuracy: {stats.get('overall_accuracy', 0.0)}")
        else:
            print(f"❌ User stats failed: {response.status_code}")
    
    async def test_admin_endpoints(self):
        """Test admin endpoints"""
        print("\n🔐 Testing Admin Endpoints...")
        
        # Test system health (should work without auth)
        response = await self.client.get(f"{BASE_URL}/admin/health")
        if response.status_code == 200:
            health = response.json()
            print(f"✅ System health: {health.get('status', 'unknown')}")
        else:
            print(f"❌ Admin health check failed: {response.status_code}")
    
    async def run_all_tests(self):
        """Run all API tests"""
        print("🚀 Starting DataCol Platform API Tests")
        print("=" * 60)
        
        try:
            await self.setup()
            
            # Basic tests
            await self.test_health()
            
            # Authentication tests
            await self.test_user_registration()
            await self.test_user_profile()
            
            # Project tests
            await self.test_project_creation()
            await self.test_project_list()
            
            # Stats tests
            await self.test_user_stats()
            
            # Admin tests
            await self.test_admin_endpoints()
            
            print("\n" + "=" * 60)
            print("🎉 All API tests completed!")
            
        except Exception as e:
            print(f"\n❌ Test failed with error: {e}")
        
        finally:
            await self.cleanup()


async def main():
    """Main test function"""
    tester = APITester()
    await tester.run_all_tests()


if __name__ == "__main__":
    asyncio.run(main())
