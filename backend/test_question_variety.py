#!/usr/bin/env python3
"""
Test script to verify question variety and randomization
"""

import requests
import json

API_BASE = "http://localhost:5000/api/v1"

def test_question_variety():
    """Test if questions are varied and not repetitive"""
    print("🧪 Testing Question Variety and Randomization")
    print("=" * 60)
    
    # Test multiple generations for the same parameters
    test_cases = [
        {"subject": "Chemistry", "level": "beginner", "count": 3},
        {"subject": "Math", "level": "intermediate", "count": 2},
        {"subject": "Physics", "level": "beginner", "count": 2}
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n🔍 Test Case {i}: {test_case['subject']} - {test_case['level']}")
        print("-" * 40)
        
        # Generate questions 3 times with same parameters
        all_questions = []
        for attempt in range(3):
            print(f"\n  Attempt {attempt + 1}:")
            try:
                response = requests.post(f"{API_BASE}/questions/generate", json=test_case)
                if response.status_code == 200:
                    data = response.json()
                    questions = data.get('questions', [])
                    all_questions.extend(questions)
                    
                    for q in questions:
                        print(f"    Q: {q['question'][:60]}...")
                        print(f"       Topic: {q.get('topic', 'N/A')}")
                else:
                    print(f"    ❌ Error: {response.status_code}")
            except Exception as e:
                print(f"    ❌ Exception: {e}")
        
        # Check for variety
        unique_questions = set(q['question'] for q in all_questions)
        unique_topics = set(q.get('topic', 'unknown') for q in all_questions)
        
        print(f"\n  📊 Variety Analysis:")
        print(f"    Total questions: {len(all_questions)}")
        print(f"    Unique questions: {len(unique_questions)}")
        print(f"    Unique topics: {len(unique_topics)}")
        print(f"    Variety score: {len(unique_questions)/len(all_questions)*100:.1f}%")
        
        if len(unique_questions) == len(all_questions):
            print(f"    ✅ Perfect variety - no duplicates!")
        elif len(unique_questions) / len(all_questions) > 0.8:
            print(f"    ✅ Good variety")
        else:
            print(f"    ⚠️  Low variety - may have duplicates")

def main():
    """Run variety tests"""
    test_question_variety()
    
    print("\n" + "=" * 60)
    print("🎯 Test completed! Check the variety scores above.")
    print("💡 Higher variety scores indicate better randomization.")

if __name__ == "__main__":
    main()
