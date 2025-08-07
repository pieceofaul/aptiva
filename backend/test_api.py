#!/usr/bin/env python3
"""
Test script for the AI Learning Platform API
Tests all endpoints to ensure they're working correctly
"""

import requests
import json
import sys
from typing import Dict, Any

# API base URL
BASE_URL = "http://localhost:8000/api/v1"

def test_endpoint(method: str, endpoint: str, data: Dict[Any, Any] = None) -> bool:
    """Test a single API endpoint"""
    url = f"{BASE_URL}{endpoint}"
    
    try:
        if method.upper() == "GET":
            response = requests.get(url)
        elif method.upper() == "POST":
            response = requests.post(url, json=data)
        else:
            print(f"❌ Unsupported method: {method}")
            return False
        
        if response.status_code == 200:
            print(f"✅ {method} {endpoint} - Success")
            return True
        else:
            print(f"❌ {method} {endpoint} - Failed ({response.status_code})")
            print(f"   Response: {response.text[:100]}...")
            return False
            
    except requests.exceptions.ConnectionError:
        print(f"❌ {method} {endpoint} - Connection failed (Is the server running?)")
        return False
    except Exception as e:
        print(f"❌ {method} {endpoint} - Error: {str(e)}")
        return False

def main():
    """Run all API tests"""
    print("🧪 Testing AI Learning Platform API")
    print("=" * 50)
    
    # Check if server is running
    try:
        response = requests.get("http://localhost:8000/health")
        if response.status_code != 200:
            print("❌ Server health check failed")
            print("💡 Make sure to start the server first: python backend/start_server.py")
            sys.exit(1)
        print("✅ Server is running")
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to server")
        print("💡 Make sure to start the server first: python backend/start_server.py")
        sys.exit(1)
    
    print("\n🔍 Testing API Endpoints...")
    print("-" * 30)
    
    tests_passed = 0
    total_tests = 0
    
    # Test question generation endpoints
    print("\n📝 Question Generation Tests:")
    
    # Test question generation
    total_tests += 1
    if test_endpoint("POST", "/questions/generate", {
        "subject": "Math",
        "level": "beginner",
        "count": 2
    }):
        tests_passed += 1
    
    # Test get subjects
    total_tests += 1
    if test_endpoint("GET", "/questions/subjects"):
        tests_passed += 1
    
    # Test get levels
    total_tests += 1
    if test_endpoint("GET", "/questions/levels"):
        tests_passed += 1
    
    # Test get limits
    total_tests += 1
    if test_endpoint("GET", "/questions/limits"):
        tests_passed += 1
    
    # Test recommendation endpoints
    print("\n💡 Recommendation Tests:")
    
    # Test subcourse recommendations
    total_tests += 1
    if test_endpoint("POST", "/recommendations/subcourses", {
        "subject": "Math",
        "level": "beginner",
        "weak_topics": ["algebra", "fractions"],
        "strong_topics": ["geometry"]
    }):
        tests_passed += 1
    
    # Test learning path
    total_tests += 1
    if test_endpoint("POST", "/recommendations/learning-path", {
        "subject": "Physics",
        "current_level": "beginner",
        "target_level": "intermediate",
        "focus_topics": ["motion", "forces"]
    }):
        tests_passed += 1
    
    # Test get topics
    total_tests += 1
    if test_endpoint("GET", "/recommendations/topics/Math"):
        tests_passed += 1
    
    # Test video endpoints
    print("\n🎥 Video Recommendation Tests:")
    
    # Test video recommendation
    total_tests += 1
    if test_endpoint("POST", "/videos/recommend", {
        "subject": "Math",
        "topic": "algebra",
        "level": "beginner"
    }):
        tests_passed += 1
    
    # Test performance-based videos
    total_tests += 1
    if test_endpoint("POST", "/videos/performance-based", {
        "subject": "Physics",
        "weak_topics": ["waves", "thermodynamics"],
        "level": "intermediate"
    }):
        tests_passed += 1
    
    # Test available video topics
    total_tests += 1
    if test_endpoint("GET", "/videos/available-topics/Chemistry"):
        tests_passed += 1
    
    # Test video search
    total_tests += 1
    if test_endpoint("GET", "/videos/search/Math?query=algebra&max_results=3"):
        tests_passed += 1
    
    # Test all videos for subject
    total_tests += 1
    if test_endpoint("GET", "/videos/all/Physics"):
        tests_passed += 1
    
    # Print results
    print("\n" + "=" * 50)
    print(f"🎯 Test Results: {tests_passed}/{total_tests} passed")
    
    if tests_passed == total_tests:
        print("🎉 All tests passed! Your API is working correctly.")
        print("\n💡 Next steps:")
        print("   1. Check the API documentation at: http://localhost:8000/docs")
        print("   2. Start building your frontend application")
        print("   3. Use the API endpoints in your React/Vue/Angular app")
    else:
        print(f"⚠️  {total_tests - tests_passed} tests failed. Please check the server logs.")
        print("\n🔧 Troubleshooting:")
        print("   1. Make sure the server is running: python backend/start_server.py")
        print("   2. Check your Gemini API key in the configuration")
        print("   3. Review server logs for detailed error messages")
    
    print("\n📚 API Documentation: http://localhost:8000/docs")
    print("🔍 API Explorer: http://localhost:8000/redoc")

if __name__ == "__main__":
    main()
