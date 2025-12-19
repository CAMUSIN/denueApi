import httpx
import json
import time

BASE_URL = "http://localhost:8000/api/v1"

def test_auth_flow():
    print("\n=== Testing Authentication Flow ===")
    
    # 1. Register a new user
    email = f"test_{int(time.time())}@example.com"
    password = "testpassword123"
    
    print(f"\n1. Registering user: {email}")
    register_data = {
        "email": email,
        "password": password,
        "full_name": "Test User"
    }
    
    try:
        response = httpx.post(f"{BASE_URL}/auth/register", json=register_data)
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            print("Registration successful")
        else:
            print(f"Registration failed: {response.text}")
            return

        # 2. Login to get token
        print(f"\n2. Logging in...")
        login_data = {
            "username": email,
            "password": password
        }
        response = httpx.post(f"{BASE_URL}/auth/login", data=login_data)
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            token_data = response.json()
            access_token = token_data["access_token"]
            print("Login successful, token received")
        else:
            print(f"Login failed: {response.text}")
            return

        # 3. Access protected /me endpoint
        print(f"\n3. Accessing /me with token...")
        headers = {"Authorization": f"Bearer {access_token}"}
        response = httpx.get(f"{BASE_URL}/auth/me", headers=headers)
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            print(f"Response: {json.dumps(response.json(), indent=2)}")
            print("Protected endpoint access successful")
        else:
            print(f"Access failed: {response.text}")

        # 4. Access /me without token (should fail)
        print(f"\n4. Accessing /me without token (should fail)...")
        response = httpx.get(f"{BASE_URL}/auth/me")
        print(f"Status: {response.status_code}")
        if response.status_code == 401:
            print("Correctly rejected unauthorized access")
        else:
            print(f"Unexpected status: {response.status_code}")

    except Exception as e:
        print(f"Error during test: {str(e)}")

if __name__ == "__main__":
    test_auth_flow()
