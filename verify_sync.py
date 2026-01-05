import urllib.request
import urllib.parse
import json
import time
from datetime import datetime, timedelta

BASE_URL = 'http://localhost:8000/api'
AUTH_URL = 'http://localhost:8000/api/auth'

def make_request(url, method='GET', data=None, headers=None):
    if headers is None:
        headers = {}
    
    if data is not None:
        data = json.dumps(data).encode('utf-8')
        headers['Content-Type'] = 'application/json'
    
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req) as response:
            return json.loads(response.read().decode('utf-8'))
    except urllib.error.HTTPError as e:
        print(f"HTTP Error {e.code}: {e.read().decode('utf-8')}")
        raise

def get_token():
    # Register/Login
    username = f"sync_test_{int(time.time())}"
    password = f"Sync@{int(time.time())}!"
    email = f"{username}@example.com"
    
    # Register
    make_request(f"{AUTH_URL}/register/", method='POST', data={
        "username": username, "password": password, "email": email
    })
    
    # Login
    response = make_request(f"{AUTH_URL}/login/", method='POST', data={
        "username": username, "password": password
    })
    return response['access']

def verify_sync():
    print("Starting verification...")
    token = get_token()
    headers = {'Authorization': f'Bearer {token}'}
    
    print("1. Creating a baby...")
    baby_res = make_request(f"{BASE_URL}/babies/", method='POST', data={
        "name": "Sync Baby",
        "birth_date": "2024-01-01",
        "gender": "male"
    }, headers=headers)
    baby_id = baby_res['id']
    
    time.sleep(1)
    # Using UTC for consistency match with server usually (assuming server expects ISO with Z)
    timestamp_after_creation = datetime.utcnow().isoformat() + "Z"
    
    print("2. Sync since before creation (should return baby)")
    past_date = (datetime.utcnow() - timedelta(minutes=5)).isoformat() + "Z"
    # URL encode params
    params = urllib.parse.urlencode({'since': past_date})
    res = make_request(f"{BASE_URL}/sync/?{params}", headers=headers)
    
    if any(b['id'] == baby_id for b in res['babies']):
        print("   SUCCESS: Baby found.")
    else:
        print("   FAILURE: Baby not found.")

    print("3. Sync since after creation (should be empty)")
    params = urllib.parse.urlencode({'since': timestamp_after_creation})
    res = make_request(f"{BASE_URL}/sync/?{params}", headers=headers)
    
    if not res['babies']:
         print("   SUCCESS: List is empty.")
    else:
         print(f"   FAILURE: List is not empty: {res['babies']}")

    print("4. Modifying baby...")
    time.sleep(1)
    make_request(f"{BASE_URL}/babies/{baby_id}/", method='PATCH', data={
        "name": "Sync Baby Updated"
    }, headers=headers)
    
    print("5. Sync since intermediate timestamp (should return updated baby)")
    params = urllib.parse.urlencode({'since': timestamp_after_creation})
    res = make_request(f"{BASE_URL}/sync/?{params}", headers=headers)
    
    if any(b['id'] == baby_id for b in res['babies']) and res['babies'][0]['name'] == "Sync Baby Updated":
        print("   SUCCESS: Updated baby found.")
    else:
        print(f"   FAILURE: {res['babies']}")

if __name__ == "__main__":
    try:
        verify_sync()
    except Exception as e:
        print(f"Error: {e}")
