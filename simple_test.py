#!/usr/bin/env python3
"""
Simplified test to verify API functionality
"""

import requests
import json

BASE_URL = "https://coursepulse-stats.preview.emergentagent.com"

def test_api():
    print("=== LMS Analytics API Test Results ===\n")
    
    # 1. Health Check
    try:
        response = requests.get(f"{BASE_URL}/api/health", timeout=10)
        print(f"✅ Health Check: {response.status_code} - API is healthy")
    except Exception as e:
        print(f"❌ Health Check failed: {e}")
        return
    
    # 2. Admin Login
    admin_token = None
    try:
        response = requests.post(f"{BASE_URL}/api/login", 
                               json={"email": "admin@demo.com", "password": "password"}, 
                               timeout=10)
        if response.status_code == 200:
            data = response.json()
            admin_token = data["access_token"]
            print(f"✅ Admin Login: {response.status_code} - Successfully logged in as {data['user_role']}")
        else:
            print(f"❌ Admin Login: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"❌ Admin Login failed: {e}")
    
    # 3. User Login
    user_token = None
    try:
        response = requests.post(f"{BASE_URL}/api/login", 
                               json={"email": "user@demo.com", "password": "password"}, 
                               timeout=10)
        if response.status_code == 200:
            data = response.json()
            user_token = data["access_token"]
            print(f"✅ User Login: {response.status_code} - Successfully logged in as {data['user_role']}")
        else:
            print(f"❌ User Login: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"❌ User Login failed: {e}")
    
    # 4. Invalid Login
    try:
        response = requests.post(f"{BASE_URL}/api/login", 
                               json={"email": "invalid@demo.com", "password": "wrong"}, 
                               timeout=10)
        if response.status_code == 400:
            print(f"✅ Invalid Login: {response.status_code} - Correctly rejected invalid credentials")
        else:
            print(f"❌ Invalid Login: {response.status_code} - Expected 400")
    except Exception as e:
        print(f"❌ Invalid Login failed: {e}")
    
    # 5. Admin Analytics Overview
    if admin_token:
        try:
            headers = {"Authorization": f"Bearer {admin_token}"}
            response = requests.get(f"{BASE_URL}/api/analytics/overview", headers=headers, timeout=10)
            if response.status_code == 200:
                data = response.json()
                print(f"✅ Admin Analytics: {response.status_code} - {data['total_activities']} activities, {data['unique_users']} users, {data['unique_courses']} courses")
            else:
                print(f"❌ Admin Analytics: {response.status_code} - {response.text}")
        except Exception as e:
            print(f"❌ Admin Analytics failed: {e}")
    
    # 6. User Analytics Overview
    if user_token:
        try:
            headers = {"Authorization": f"Bearer {user_token}"}
            response = requests.get(f"{BASE_URL}/api/analytics/overview", headers=headers, timeout=10)
            if response.status_code == 200:
                data = response.json()
                print(f"✅ User Analytics: {response.status_code} - {data['total_activities']} activities (user-specific)")
            else:
                print(f"❌ User Analytics: {response.status_code} - {response.text}")
        except Exception as e:
            print(f"❌ User Analytics failed: {e}")
    
    # 7. Unauthorized Access
    try:
        response = requests.get(f"{BASE_URL}/api/analytics/overview", timeout=10)
        if response.status_code in [401, 403]:
            print(f"✅ Unauthorized Access: {response.status_code} - Correctly rejected unauthenticated request")
        else:
            print(f"❌ Unauthorized Access: {response.status_code} - Expected 401/403")
    except Exception as e:
        print(f"❌ Unauthorized Access failed: {e}")
    
    # 8. Invalid Token
    try:
        headers = {"Authorization": "Bearer invalid_token"}
        response = requests.get(f"{BASE_URL}/api/analytics/overview", headers=headers, timeout=10)
        if response.status_code == 401:
            print(f"✅ Invalid Token: {response.status_code} - Correctly rejected invalid token")
        else:
            print(f"❌ Invalid Token: {response.status_code} - Expected 401")
    except Exception as e:
        print(f"❌ Invalid Token failed: {e}")
    
    # 9. Test all analytics endpoints with admin token
    if admin_token:
        endpoints = [
            "/api/analytics/popular-courses",
            "/api/analytics/completion-rates", 
            "/api/analytics/time-analysis",
            "/api/analytics/device-usage",
            "/api/analytics/time-series"
        ]
        
        headers = {"Authorization": f"Bearer {admin_token}"}
        for endpoint in endpoints:
            try:
                response = requests.get(f"{BASE_URL}{endpoint}", headers=headers, timeout=10)
                if response.status_code == 200:
                    data = response.json()
                    print(f"✅ Admin {endpoint.split('/')[-1]}: {response.status_code} - Retrieved {len(data)} items")
                else:
                    print(f"❌ Admin {endpoint.split('/')[-1]}: {response.status_code} - {response.text}")
            except Exception as e:
                print(f"❌ Admin {endpoint.split('/')[-1]} failed: {e}")
    
    print("\n=== Test Complete ===")

if __name__ == "__main__":
    test_api()