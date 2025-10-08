#!/usr/bin/env python3
"""
LMS Analytics Dashboard Backend API Test Suite
Tests all authentication, analytics, and authorization endpoints
"""

import requests
import json
import sys
from datetime import datetime
import time

# API Base URL from the review request
BASE_URL = "https://coursepulse-stats.preview.emergentagent.com"

class LMSAnalyticsAPITester:
    def __init__(self):
        self.base_url = BASE_URL
        self.admin_token = None
        self.user_token = None
        self.admin_user_id = None
        self.user_user_id = None
        self.test_results = []
        
    def log_test(self, test_name, success, message, details=None):
        """Log test results"""
        result = {
            "test": test_name,
            "success": success,
            "message": message,
            "timestamp": datetime.now().isoformat(),
            "details": details
        }
        self.test_results.append(result)
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status}: {test_name} - {message}")
        if details and not success:
            print(f"   Details: {details}")
    
    def make_request(self, method, endpoint, headers=None, json_data=None):
        """Make HTTP request with error handling"""
        url = f"{self.base_url}{endpoint}"
        try:
            if method.upper() == "GET":
                response = requests.get(url, headers=headers, timeout=30)
            elif method.upper() == "POST":
                response = requests.post(url, headers=headers, json=json_data, timeout=30)
            else:
                raise ValueError(f"Unsupported method: {method}")
            
            return response
        except requests.exceptions.RequestException as e:
            print(f"Request exception for {url}: {e}")
            return None
    
    def test_authentication_endpoints(self):
        """Test all authentication endpoints"""
        print("\n=== Testing Authentication Endpoints ===")
        
        # Test 1: Admin login with correct credentials
        admin_login_data = {
            "email": "admin@demo.com",
            "password": "password"
        }
        
        response = self.make_request("POST", "/api/login", json_data=admin_login_data)
        if response and response.status_code == 200:
            data = response.json()
            if "access_token" in data and "user_role" in data:
                self.admin_token = data["access_token"]
                self.admin_user_id = data.get("user_id")
                self.log_test("Admin Login", True, f"Successfully logged in as admin, role: {data['user_role']}")
            else:
                self.log_test("Admin Login", False, "Missing required fields in response", data)
        else:
            error_msg = response.text if response else "Request failed"
            self.log_test("Admin Login", False, f"Login failed with status {response.status_code if response else 'N/A'}", error_msg)
        
        # Test 2: User login with correct credentials
        user_login_data = {
            "email": "user@demo.com", 
            "password": "password"
        }
        
        response = self.make_request("POST", "/api/login", json_data=user_login_data)
        if response and response.status_code == 200:
            data = response.json()
            if "access_token" in data and "user_role" in data:
                self.user_token = data["access_token"]
                self.user_user_id = data.get("user_id")
                self.log_test("User Login", True, f"Successfully logged in as user, role: {data['user_role']}")
            else:
                self.log_test("User Login", False, "Missing required fields in response", data)
        else:
            error_msg = response.text if response else "Request failed"
            self.log_test("User Login", False, f"Login failed with status {response.status_code if response else 'N/A'}", error_msg)
        
        # Test 3: Invalid credentials
        invalid_login_data = {
            "email": "invalid@demo.com",
            "password": "wrongpassword"
        }
        
        response = self.make_request("POST", "/api/login", json_data=invalid_login_data)
        if response and response.status_code == 400:
            data = response.json()
            if "detail" in data and "Invalid email or password" in data["detail"]:
                self.log_test("Invalid Login", True, "Correctly rejected invalid credentials")
            else:
                self.log_test("Invalid Login", False, "Unexpected error message", data)
        else:
            status = response.status_code if response else "N/A"
            error_msg = response.text if response else "Request failed"
            self.log_test("Invalid Login", False, f"Expected 400 status, got {status}", error_msg)
        
        # Test 4: User registration
        new_user_data = {
            "username": "testuser123",
            "email": "testuser123@demo.com",
            "password": "testpassword123",
            "role": "user"
        }
        
        response = self.make_request("POST", "/api/register", json_data=new_user_data)
        if response and response.status_code == 200:
            data = response.json()
            if "access_token" in data:
                self.log_test("User Registration", True, "Successfully registered new user")
            else:
                self.log_test("User Registration", False, "Missing access_token in response", data)
        else:
            # Registration might fail if user already exists, which is acceptable
            status = response.status_code if response else "N/A"
            error_msg = response.text if response else "Request failed"
            if response and response.status_code == 400 and "already registered" in error_msg:
                self.log_test("User Registration", True, "User already exists (expected behavior)")
            else:
                self.log_test("User Registration", False, f"Registration failed with status {status}", error_msg)
    
    def test_analytics_endpoints_admin(self):
        """Test analytics endpoints with admin access"""
        print("\n=== Testing Analytics Endpoints (Admin Access) ===")
        
        if not self.admin_token:
            self.log_test("Admin Analytics Setup", False, "No admin token available for testing")
            return
        
        headers = {"Authorization": f"Bearer {self.admin_token}"}
        
        # Test analytics overview
        response = self.make_request("GET", "/api/analytics/overview", headers=headers)
        if response and response.status_code == 200:
            data = response.json()
            required_fields = ["total_activities", "unique_users", "unique_courses", "completion_rate"]
            if all(field in data for field in required_fields):
                self.log_test("Admin Analytics Overview", True, f"Retrieved overview data: {data['total_activities']} activities, {data['unique_users']} users, {data['unique_courses']} courses")
            else:
                self.log_test("Admin Analytics Overview", False, "Missing required fields in response", data)
        else:
            status = response.status_code if response else "N/A"
            error_msg = response.text if response else "Request failed"
            self.log_test("Admin Analytics Overview", False, f"Failed with status {status}", error_msg)
        
        # Test popular courses
        response = self.make_request("GET", "/api/analytics/popular-courses", headers=headers)
        if response and response.status_code == 200:
            data = response.json()
            if isinstance(data, list) and len(data) > 0:
                sample_course = data[0]
                if "course" in sample_course and "enrollments" in sample_course:
                    self.log_test("Admin Popular Courses", True, f"Retrieved {len(data)} popular courses")
                else:
                    self.log_test("Admin Popular Courses", False, "Invalid course data structure", sample_course)
            else:
                self.log_test("Admin Popular Courses", True, "Retrieved empty courses list (acceptable)")
        else:
            status = response.status_code if response else "N/A"
            error_msg = response.text if response else "Request failed"
            self.log_test("Admin Popular Courses", False, f"Failed with status {status}", error_msg)
        
        # Test completion rates
        response = self.make_request("GET", "/api/analytics/completion-rates", headers=headers)
        if response and response.status_code == 200:
            data = response.json()
            if isinstance(data, list):
                total_percentage = sum(item.get("percentage", 0) for item in data)
                self.log_test("Admin Completion Rates", True, f"Retrieved completion rates, total percentage: {total_percentage}%")
            else:
                self.log_test("Admin Completion Rates", False, "Expected list response", data)
        else:
            status = response.status_code if response else "N/A"
            error_msg = response.text if response else "Request failed"
            self.log_test("Admin Completion Rates", False, f"Failed with status {status}", error_msg)
        
        # Test time analysis
        response = self.make_request("GET", "/api/analytics/time-analysis", headers=headers)
        if response and response.status_code == 200:
            data = response.json()
            if isinstance(data, list):
                self.log_test("Admin Time Analysis", True, f"Retrieved time analysis for {len(data)} courses")
            else:
                self.log_test("Admin Time Analysis", False, "Expected list response", data)
        else:
            status = response.status_code if response else "N/A"
            error_msg = response.text if response else "Request failed"
            self.log_test("Admin Time Analysis", False, f"Failed with status {status}", error_msg)
        
        # Test device usage
        response = self.make_request("GET", "/api/analytics/device-usage", headers=headers)
        if response and response.status_code == 200:
            data = response.json()
            if isinstance(data, list):
                total_percentage = sum(item.get("percentage", 0) for item in data)
                self.log_test("Admin Device Usage", True, f"Retrieved device usage, total percentage: {total_percentage}%")
            else:
                self.log_test("Admin Device Usage", False, "Expected list response", data)
        else:
            status = response.status_code if response else "N/A"
            error_msg = response.text if response else "Request failed"
            self.log_test("Admin Device Usage", False, f"Failed with status {status}", error_msg)
        
        # Test time series
        response = self.make_request("GET", "/api/analytics/time-series", headers=headers)
        if response and response.status_code == 200:
            data = response.json()
            if isinstance(data, list):
                self.log_test("Admin Time Series", True, f"Retrieved time series data with {len(data)} data points")
            else:
                self.log_test("Admin Time Series", False, "Expected list response", data)
        else:
            status = response.status_code if response else "N/A"
            error_msg = response.text if response else "Request failed"
            self.log_test("Admin Time Series", False, f"Failed with status {status}", error_msg)
    
    def test_analytics_endpoints_user(self):
        """Test analytics endpoints with user access"""
        print("\n=== Testing Analytics Endpoints (User Access) ===")
        
        if not self.user_token:
            self.log_test("User Analytics Setup", False, "No user token available for testing")
            return
        
        headers = {"Authorization": f"Bearer {self.user_token}"}
        
        # Test analytics overview (user should see only their data)
        response = self.make_request("GET", "/api/analytics/overview", headers=headers)
        if response and response.status_code == 200:
            data = response.json()
            # For user, unique_users should be 0 (not shown to regular users)
            if "total_activities" in data and data.get("unique_users") == 0:
                self.log_test("User Analytics Overview", True, f"Retrieved user-specific overview: {data['total_activities']} activities")
            else:
                self.log_test("User Analytics Overview", False, "User data not properly filtered", data)
        else:
            status = response.status_code if response else "N/A"
            error_msg = response.text if response else "Request failed"
            self.log_test("User Analytics Overview", False, f"Failed with status {status}", error_msg)
        
        # Test other endpoints with user token
        endpoints = [
            ("/api/analytics/popular-courses", "User Popular Courses"),
            ("/api/analytics/completion-rates", "User Completion Rates"),
            ("/api/analytics/time-analysis", "User Time Analysis"),
            ("/api/analytics/device-usage", "User Device Usage"),
            ("/api/analytics/time-series", "User Time Series")
        ]
        
        for endpoint, test_name in endpoints:
            response = self.make_request("GET", endpoint, headers=headers)
            if response and response.status_code == 200:
                data = response.json()
                if isinstance(data, list):
                    self.log_test(test_name, True, f"Retrieved user-specific data with {len(data)} items")
                else:
                    self.log_test(test_name, False, "Expected list response", data)
            else:
                status = response.status_code if response else "N/A"
                error_msg = response.text if response else "Request failed"
                self.log_test(test_name, False, f"Failed with status {status}", error_msg)
    
    def test_authorization(self):
        """Test authorization and access control"""
        print("\n=== Testing Authorization ===")
        
        # Test accessing endpoints without authentication
        endpoints = [
            "/api/analytics/overview",
            "/api/analytics/popular-courses",
            "/api/analytics/completion-rates"
        ]
        
        for endpoint in endpoints:
            response = self.make_request("GET", endpoint)
            if response and response.status_code in [401, 403]:
                data = response.json()
                if "detail" in data and "Not authenticated" in data["detail"]:
                    self.log_test(f"Unauthorized Access {endpoint}", True, "Correctly rejected unauthenticated request")
                else:
                    self.log_test(f"Unauthorized Access {endpoint}", True, f"Correctly rejected with status {response.status_code}")
            else:
                status = response.status_code if response else "N/A"
                error_msg = response.text if response else "Request failed"
                self.log_test(f"Unauthorized Access {endpoint}", False, f"Expected 401/403, got {status}", error_msg)
        
        # Test accessing with invalid token
        invalid_headers = {"Authorization": "Bearer invalid_token_here"}
        response = self.make_request("GET", "/api/analytics/overview", headers=invalid_headers)
        if response and response.status_code == 401:
            data = response.json()
            if "detail" in data and "Invalid authentication credentials" in data["detail"]:
                self.log_test("Invalid Token Access", True, "Correctly rejected invalid token")
            else:
                self.log_test("Invalid Token Access", True, "Correctly rejected invalid token with 401")
        else:
            status = response.status_code if response else "N/A"
            error_msg = response.text if response else "Request failed"
            self.log_test("Invalid Token Access", False, f"Expected 401, got {status}", error_msg)
    
    def test_health_endpoint(self):
        """Test health check endpoint"""
        print("\n=== Testing Health Endpoint ===")
        
        response = self.make_request("GET", "/api/health")
        if response and response.status_code == 200:
            data = response.json()
            if "status" in data and data["status"] == "healthy":
                self.log_test("Health Check", True, "API is healthy")
            else:
                self.log_test("Health Check", False, "Unexpected health response", data)
        else:
            status = response.status_code if response else "N/A"
            error_msg = response.text if response else "Request failed"
            self.log_test("Health Check", False, f"Health check failed with status {status}", error_msg)
    
    def run_all_tests(self):
        """Run all test suites"""
        print(f"Starting LMS Analytics Dashboard API Tests")
        print(f"Base URL: {self.base_url}")
        print("=" * 60)
        
        # Run test suites in order
        self.test_health_endpoint()
        self.test_authentication_endpoints()
        self.test_analytics_endpoints_admin()
        self.test_analytics_endpoints_user()
        self.test_authorization()
        
        # Print summary
        self.print_summary()
    
    def print_summary(self):
        """Print test summary"""
        print("\n" + "=" * 60)
        print("TEST SUMMARY")
        print("=" * 60)
        
        total_tests = len(self.test_results)
        passed_tests = sum(1 for result in self.test_results if result["success"])
        failed_tests = total_tests - passed_tests
        
        print(f"Total Tests: {total_tests}")
        print(f"Passed: {passed_tests}")
        print(f"Failed: {failed_tests}")
        print(f"Success Rate: {(passed_tests/total_tests)*100:.1f}%")
        
        if failed_tests > 0:
            print("\nFAILED TESTS:")
            for result in self.test_results:
                if not result["success"]:
                    print(f"❌ {result['test']}: {result['message']}")
        
        print("\n" + "=" * 60)
        
        return failed_tests == 0

if __name__ == "__main__":
    tester = LMSAnalyticsAPITester()
    success = tester.run_all_tests()
    
    # Exit with appropriate code
    sys.exit(0 if success else 1)