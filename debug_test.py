#!/usr/bin/env python3
"""
Debug script to investigate the authorization issues
"""

import requests
import json

BASE_URL = "https://coursepulse-stats.preview.emergentagent.com"

def debug_request(method, endpoint, headers=None, json_data=None):
    """Debug HTTP request"""
    url = f"{BASE_URL}{endpoint}"
    print(f"\n=== {method} {url} ===")
    
    try:
        if method.upper() == "GET":
            response = requests.get(url, headers=headers, timeout=30)
        elif method.upper() == "POST":
            response = requests.post(url, headers=headers, json=json_data, timeout=30)
        
        print(f"Status Code: {response.status_code}")
        print(f"Headers: {dict(response.headers)}")
        
        try:
            data = response.json()
            print(f"Response: {json.dumps(data, indent=2)}")
        except:
            print(f"Response Text: {response.text}")
            
        return response
        
    except requests.exceptions.RequestException as e:
        print(f"Request Exception: {e}")
        return None

# Test invalid login
print("=== Testing Invalid Login ===")
invalid_login_data = {
    "email": "invalid@demo.com",
    "password": "wrongpassword"
}
debug_request("POST", "/api/login", json_data=invalid_login_data)

# Test unauthorized access
print("\n=== Testing Unauthorized Access ===")
debug_request("GET", "/api/analytics/overview")

# Test invalid token
print("\n=== Testing Invalid Token ===")
invalid_headers = {"Authorization": "Bearer invalid_token_here"}
debug_request("GET", "/api/analytics/overview", headers=invalid_headers)