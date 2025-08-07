#!/usr/bin/env python3
"""
Test script to verify API connection and functionality
"""

import requests
import json

API_BASE = "http://localhost:5000/api/v1"

def test_health():
    """Test health endpoint"""
    try:
        response = requests.get("http://localhost:5000/health")
        print(f"✅ Health Check: {response.status_code}")
        print(f"   Response: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Health Check Failed: {e}")
        return False

def test_subjects():
    """Test subjects endpoint"""
    try:
        response = requests.get(f"{API_BASE}/questions/subjects")
        print(f"✅ Subjects: {response.status_code}")
        print(f"   Subjects: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Subjects Failed: {e}")
        return False

def test_question_generation():
    """Test question generation"""
    try:
        payload = {
            "subject": "Math",
            "level": "beginner",
            "count": 2
        }
        response = requests.post(f"{API_BASE}/questions/generate", json=payload)
        print(f"✅ Question Generation: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"   Generated {len(data.get('questions', []))} questions")
            if data.get('questions'):
                print(f"   Sample question: {data['questions'][0]['question'][:50]}...")
        else:
            print(f"   Error: {response.text}")
        
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Question Generation Failed: {e}")
        return False

def test_video_recommendations():
    """Test video recommendations"""
    try:
        payload = {
            "subject": "Math",
            "topic": "algebra"
        }
        response = requests.post(f"{API_BASE}/videos/recommend", json=payload)
        print(f"✅ Video Recommendations: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"   Video: {data.get('video', {}).get('title', 'N/A')}")
        else:
            print(f"   Error: {response.text}")
        
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Video Recommendations Failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🧪 Testing AI Learning Platform API")
    print("=" * 50)
    
    tests = [
        ("Health Check", test_health),
        ("Subjects Endpoint", test_subjects),
        ("Question Generation", test_question_generation),
        ("Video Recommendations", test_video_recommendations)
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"\n🔍 Testing {test_name}...")
        result = test_func()
        results.append((test_name, result))
    
    print("\n" + "=" * 50)
    print("📊 Test Results:")
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"   {test_name}: {status}")
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    print(f"\n🎯 Overall: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All systems are GO! Your API is ready to use!")
    else:
        print("⚠️  Some tests failed. Check the errors above.")

if __name__ == "__main__":
    main()
