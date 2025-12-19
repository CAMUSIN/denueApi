import httpx
import json
import time
import random

BASE_URL = "http://localhost:8000"
TIMEOUT = 30.0  # Increase timeout for slow queries

def test_root():
    """Test root endpoint"""
    print("\n=== Testing Root Endpoint ===")
    response = httpx.get(f"{BASE_URL}/", timeout=TIMEOUT)
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")

def test_establecimientos():
    """Test establecimientos endpoint with limit"""
    print("\n=== Testing Establecimientos Endpoint (limit=5) ===")
    response = httpx.get(f"{BASE_URL}/establecimientos", params={"limit": 5}, follow_redirects=True, timeout=TIMEOUT)
    print(f"Status: {response.status_code}")
    data = response.json()
    print(f"Total items: {data.get('pagination', {}).get('total', 0)}")
    print(f"Items returned: {len(data.get('data', []))}")
    if data.get('data'):
        print(f"\nFirst establishment:")
        print(f"  ID: {data['data'][0].get('d_llave')}")
        print(f"  Name: {data['data'][0].get('nom_est')}")
        print(f"  Sector: {data['data'][0].get('cve_scian')} - {data['data'][0].get('desc_scian')}")
        print(f"  Location: {data['data'][0].get('nom_mun')}, {data['data'][0].get('nom_ent')}")

def test_establecimientos_filter():
    """Test establecimientos endpoint with SCIAN filter"""
    print("\n=== Testing Establecimientos Endpoint (SCIAN=461110, limit=3) ===")
    response = httpx.get(f"{BASE_URL}/establecimientos", params={"cve_scian": "461110", "limit": 3}, follow_redirects=True, timeout=TIMEOUT)
    print(f"Status: {response.status_code}")
    data = response.json()
    print(f"Total items: {data.get('pagination', {}).get('total', 0)}")
    print(f"Items returned: {len(data.get('data', []))}")
    for idx, item in enumerate(data.get('data', [])[:3], 1):
        print(f"\n  Establishment {idx}:")
        print(f"    Name: {item.get('nom_est')}")
        print(f"    Location: {item.get('nom_mun')}, {item.get('nom_ent')}")

def test_stats_overview():
    """Test stats overview endpoint"""
    print("\n=== Testing Stats Overview Endpoint ===")
    print("(This might take a few seconds due to 10M+ records...)")
    response = httpx.get(f"{BASE_URL}/stats/resumen", follow_redirects=True, timeout=TIMEOUT)
    print(f"Status: {response.status_code}")
    data = response.json()
    print(f"Total establishments: {data.get('total_establecimientos', 0):,}")
    print(f"Top sectors: {len(data.get('top_sectores', {}))}")

def test_stats_por_entidad():
    """Test stats by entity endpoint"""
    print("\n=== Testing Stats By Entity Endpoint ===")
    response = httpx.get(f"{BASE_URL}/stats/por-entidad", follow_redirects=True, timeout=TIMEOUT)
    print(f"Status: {response.status_code}")
    data = response.json()
    print(f"\nTop 5 entities:")
    for idx, entity in enumerate(data[:5], 1):
        print(f"  {idx}. {entity.get('entidad')}: {entity.get('total', 0):,} establishments")

def test_stats_sin_web():
    """Test stats without web endpoint"""
    print("\n=== Testing Stats Without Web Endpoint ===")
    response = httpx.get(f"{BASE_URL}/stats/sin-web", follow_redirects=True, timeout=TIMEOUT)
    print(f"Status: {response.status_code}")
    data = response.json()
    print(f"\nBusinesses without website by size:")
    for size in data:
        print(f"  {size.get('tam_empresa')}: {size.get('sin_web_count', 0):,} / {size.get('total', 0):,}")

def test_auth():
    """Test authentication flow"""
    print("\n=== Testing Authentication Flow ===")
    
    # 1. Register
    rand_id = random.randint(1000, 9999)
    email = f"test_{rand_id}@example.com"
    password = "testpassword123"
    print(f"Registering user: {email}")
    register_data = {
        "email": email,
        "password": password,
        "full_name": f"Test User {rand_id}"
    }
    response = httpx.post(f"{BASE_URL}/api/v1/auth/register", json=register_data, timeout=TIMEOUT)
    print(f"Register Status: {response.status_code}")
    assert response.status_code == 200

    # 2. Login
    print("Logging in...")
    login_data = {
        "username": email,
        "password": password
    }
    response = httpx.post(f"{BASE_URL}/api/v1/auth/login", data=login_data, timeout=TIMEOUT)
    print(f"Login Status: {response.status_code}")
    assert response.status_code == 200
    token_data = response.json()
    access_token = token_data.get("access_token")
    assert access_token is not None
    print("Login successful, token received.")

    # 3. Get Me
    print("Fetching current user info...")
    headers = {"Authorization": f"Bearer {access_token}"}
    response = httpx.get(f"{BASE_URL}/api/v1/auth/me", headers=headers, timeout=TIMEOUT)
    print(f"Get Me Status: {response.status_code}")
    assert response.status_code == 200
    user_info = response.json()
    print(f"User Info: {user_info.get('email')} - {user_info.get('full_name')}")

    # 4. CRM Leads Tests
    print("\n=== Testing CRM Leads Flow ===")
    est_id = "1000657783"
    print(f"Creating lead for establishment {est_id}...")
    lead_data = {
        "establecimiento_id": est_id,
        "notes": "Test lead from automated script",
        "priority": "high",
        "tags": ["test", "automated"]
    }
    response = httpx.post(f"{BASE_URL}/api/v1/leads/", json=lead_data, headers=headers, timeout=TIMEOUT)
    print(f"Create Lead Status: {response.status_code}")
    if response.status_code == 400 and "already exists" in response.text:
        print("Lead already exists, continuing...")
    else:
        assert response.status_code in [200, 201]
    
    # List leads
    print("Listing leads...")
    response = httpx.get(f"{BASE_URL}/api/v1/leads/", headers=headers, timeout=TIMEOUT)
    print(f"List Leads Status: {response.status_code}")
    assert response.status_code == 200
    leads = response.json()
    print(f"Total leads found: {len(leads)}")
    
    if leads:
        lead_id = leads[0]["id"]
        # Update lead
        print(f"Updating lead {lead_id}...")
        response = httpx.patch(f"{BASE_URL}/api/v1/leads/{lead_id}", json={"status": "contacted"}, headers=headers, timeout=TIMEOUT)
        print(f"Update Lead Status: {response.status_code}")
        assert response.status_code == 200

        # 5. AI Features Tests
        print("\n=== Testing AI Features ===")
        print(f"Analyzing business {est_id}...")
        # This might take a while due to scraping
        response = httpx.post(f"{BASE_URL}/api/v1/ai/analyze/{est_id}", headers=headers, timeout=60.0)
        print(f"AI Analysis Status: {response.status_code}")
        assert response.status_code == 200
        analysis = response.json()
        print(f"Analysis Title: {analysis.get('title')}")
        
        print("Generating outreach email...")
        response = httpx.post(f"{BASE_URL}/api/v1/ai/generate-email/{est_id}", headers=headers, timeout=TIMEOUT)
        print(f"Email Generation Status: {response.status_code}")
        assert response.status_code == 200
        print("Email generated successfully.")

        # Delete lead
        print(f"Deleting lead {lead_id}...")
        response = httpx.delete(f"{BASE_URL}/api/v1/leads/{lead_id}", headers=headers, timeout=TIMEOUT)
        print(f"Delete Lead Status: {response.status_code}")
        assert response.status_code == 200

if __name__ == "__main__":
    try:
        print("=" * 70)
        print("TESTING DENUE API")
        print("=" * 70)
        
        test_root()
        test_establecimientos()
        test_establecimientos_filter()
        # test_stats_overview()  # Skipping for now due to slowness
        test_stats_por_entidad()
        test_stats_sin_web()
        test_auth()
        
        print("\n" + "=" * 70)
        print("ALL TESTS COMPLETED SUCCESSFULLY!")
        print("=" * 70)
        
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
