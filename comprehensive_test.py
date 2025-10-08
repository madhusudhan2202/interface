#!/usr/bin/env python3
"""
Comprehensive LMS Analytics API Test Suite
"""

import requests
import json

BASE_URL = "https://coursepulse-stats.preview.emergentagent.com"

def comprehensive_test():
    print("=== COMPREHENSIVE LMS ANALYTICS API TEST ===\n")
    
    results = {
        "total_tests": 0,
        "passed": 0,
        "failed": 0,
        "details": []
    }
    
    def log_result(test_name, success, message):
        results["total_tests"] += 1
        if success:
            results["passed"] += 1
            print(f"✅ {test_name}: {message}")
        else:
            results["failed"] += 1
            print(f"❌ {test_name}: {message}")
        results["details"].append({"test": test_name, "success": success, "message": message})
    
    # 1. Health Check
    try:
        response = requests.get(f"{BASE_URL}/api/health", timeout=10)
        log_result("Health Check", response.status_code == 200, f"API health status: {response.status_code}")
    except Exception as e:
        log_result("Health Check", False, f"Request failed: {e}")
    
    # 2. Authentication Tests
    admin_token = None
    user_token = None
    
    # Admin login
    try:
        response = requests.post(f"{BASE_URL}/api/login", 
                               json={"email": "admin@demo.com", "password": "password"}, 
                               timeout=10)
        if response.status_code == 200:
            data = response.json()
            admin_token = data["access_token"]
            log_result("Admin Login", True, f"Successfully authenticated as {data['user_role']}")
        else:
            log_result("Admin Login", False, f"Status {response.status_code}: {response.text}")
    except Exception as e:
        log_result("Admin Login", False, f"Request failed: {e}")
    
    # User login
    try:
        response = requests.post(f"{BASE_URL}/api/login", 
                               json={"email": "user@demo.com", "password": "password"}, 
                               timeout=10)
        if response.status_code == 200:
            data = response.json()
            user_token = data["access_token"]
            log_result("User Login", True, f"Successfully authenticated as {data['user_role']}")
        else:
            log_result("User Login", False, f"Status {response.status_code}: {response.text}")
    except Exception as e:
        log_result("User Login", False, f"Request failed: {e}")
    
    # Invalid credentials
    try:
        response = requests.post(f"{BASE_URL}/api/login", 
                               json={"email": "invalid@demo.com", "password": "wrong"}, 
                               timeout=10)
        log_result("Invalid Credentials", response.status_code == 400, f"Correctly rejected invalid login (status: {response.status_code})")
    except Exception as e:
        log_result("Invalid Credentials", False, f"Request failed: {e}")
    
    # 3. Authorization Tests
    # Unauthorized access
    try:
        response = requests.get(f"{BASE_URL}/api/analytics/overview", timeout=10)
        log_result("Unauthorized Access", response.status_code in [401, 403], f"Correctly blocked unauthenticated request (status: {response.status_code})")
    except Exception as e:
        log_result("Unauthorized Access", False, f"Request failed: {e}")
    
    # Invalid token
    try:
        headers = {"Authorization": "Bearer invalid_token"}
        response = requests.get(f"{BASE_URL}/api/analytics/overview", headers=headers, timeout=10)
        log_result("Invalid Token", response.status_code == 401, f"Correctly rejected invalid token (status: {response.status_code})")
    except Exception as e:
        log_result("Invalid Token", False, f"Request failed: {e}")
    
    # 4. Admin Analytics Tests
    if admin_token:
        headers = {"Authorization": f"Bearer {admin_token}"}
        
        # Overview
        try:
            response = requests.get(f"{BASE_URL}/api/analytics/overview", headers=headers, timeout=10)
            if response.status_code == 200:
                data = response.json()
                expected_fields = ["total_activities", "unique_users", "unique_courses", "completion_rate"]
                has_all_fields = all(field in data for field in expected_fields)
                log_result("Admin Overview", has_all_fields, f"Retrieved overview: {data['total_activities']} activities, {data['unique_users']} users, {data['unique_courses']} courses")
            else:
                log_result("Admin Overview", False, f"Status {response.status_code}: {response.text}")
        except Exception as e:
            log_result("Admin Overview", False, f"Request failed: {e}")
        
        # Popular Courses
        try:
            response = requests.get(f"{BASE_URL}/api/analytics/popular-courses", headers=headers, timeout=10)
            if response.status_code == 200:
                data = response.json()
                log_result("Admin Popular Courses", isinstance(data, list), f"Retrieved {len(data)} popular courses")
            else:
                log_result("Admin Popular Courses", False, f"Status {response.status_code}: {response.text}")
        except Exception as e:
            log_result("Admin Popular Courses", False, f"Request failed: {e}")
        
        # Completion Rates
        try:
            response = requests.get(f"{BASE_URL}/api/analytics/completion-rates", headers=headers, timeout=10)
            if response.status_code == 200:
                data = response.json()
                total_percentage = sum(item.get("percentage", 0) for item in data)
                log_result("Admin Completion Rates", abs(total_percentage - 100) < 0.1, f"Completion rates sum to {total_percentage}% (expected ~100%)")
            else:
                log_result("Admin Completion Rates", False, f"Status {response.status_code}: {response.text}")
        except Exception as e:
            log_result("Admin Completion Rates", False, f"Request failed: {e}")
        
        # Time Analysis
        try:
            response = requests.get(f"{BASE_URL}/api/analytics/time-analysis", headers=headers, timeout=10)
            if response.status_code == 200:
                data = response.json()
                log_result("Admin Time Analysis", isinstance(data, list), f"Retrieved time analysis for {len(data)} courses")
            else:
                log_result("Admin Time Analysis", False, f"Status {response.status_code}: {response.text}")
        except Exception as e:
            log_result("Admin Time Analysis", False, f"Request failed: {e}")
        
        # Device Usage
        try:
            response = requests.get(f"{BASE_URL}/api/analytics/device-usage", headers=headers, timeout=10)
            if response.status_code == 200:
                data = response.json()
                total_percentage = sum(item.get("percentage", 0) for item in data)
                log_result("Admin Device Usage", abs(total_percentage - 100) < 0.1, f"Device usage percentages sum to {total_percentage}% (expected ~100%)")
            else:
                log_result("Admin Device Usage", False, f"Status {response.status_code}: {response.text}")
        except Exception as e:
            log_result("Admin Device Usage", False, f"Request failed: {e}")
        
        # Time Series
        try:
            response = requests.get(f"{BASE_URL}/api/analytics/time-series", headers=headers, timeout=10)
            if response.status_code == 200:
                data = response.json()
                log_result("Admin Time Series", isinstance(data, list), f"Retrieved {len(data)} time series data points")
            else:
                log_result("Admin Time Series", False, f"Status {response.status_code}: {response.text}")
        except Exception as e:
            log_result("Admin Time Series", False, f"Request failed: {e}")
    
    # 5. User Analytics Tests (should show filtered data)
    if user_token:
        headers = {"Authorization": f"Bearer {user_token}"}
        
        # User Overview (should not show unique_users for regular users)
        try:
            response = requests.get(f"{BASE_URL}/api/analytics/overview", headers=headers, timeout=10)
            if response.status_code == 200:
                data = response.json()
                user_filtered = data.get("unique_users") == 0  # Regular users shouldn't see this metric
                log_result("User Overview", user_filtered, f"User-specific overview: {data['total_activities']} activities (properly filtered)")
            else:
                log_result("User Overview", False, f"Status {response.status_code}: {response.text}")
        except Exception as e:
            log_result("User Overview", False, f"Request failed: {e}")
        
        # Test other user endpoints
        user_endpoints = [
            ("popular-courses", "User Popular Courses"),
            ("completion-rates", "User Completion Rates"),
            ("time-analysis", "User Time Analysis"),
            ("device-usage", "User Device Usage"),
            ("time-series", "User Time Series")
        ]
        
        for endpoint, test_name in user_endpoints:
            try:
                response = requests.get(f"{BASE_URL}/api/analytics/{endpoint}", headers=headers, timeout=10)
                if response.status_code == 200:
                    data = response.json()
                    log_result(test_name, isinstance(data, list), f"Retrieved {len(data)} user-specific items")
                else:
                    log_result(test_name, False, f"Status {response.status_code}: {response.text}")
            except Exception as e:
                log_result(test_name, False, f"Request failed: {e}")
    
    # 6. Data Validation Tests
    print(f"\n=== DATA VALIDATION SUMMARY ===")
    print(f"Expected data summary from review request:")
    print(f"- Total activities: 1127")
    print(f"- Unique users: 51") 
    print(f"- Unique courses: 24")
    print(f"- Demo users: admin@demo.com (admin), user@demo.com (user)")
    
    # Print final summary
    print(f"\n=== FINAL TEST SUMMARY ===")
    print(f"Total Tests: {results['total_tests']}")
    print(f"Passed: {results['passed']}")
    print(f"Failed: {results['failed']}")
    print(f"Success Rate: {(results['passed']/results['total_tests'])*100:.1f}%")
    
    if results['failed'] > 0:
        print(f"\nFAILED TESTS:")
        for detail in results['details']:
            if not detail['success']:
                print(f"❌ {detail['test']}: {detail['message']}")
    
    return results['failed'] == 0

if __name__ == "__main__":
    comprehensive_test()