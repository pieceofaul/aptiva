"""
Demo script for the AI Learning Platform
Shows how to use all the AI components together
"""

import sys
import os
import json

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from logic.generate_question import generate_questions
from logic.recommend_subcourse import recommend_subcourses, create_learning_path
from logic.get_video_recommendation import get_video, get_help_videos, create_video_playlist

def demo_question_generation():
    """Demonstrate question generation for all subjects and levels"""
    print("🧠 QUESTION GENERATION DEMO")
    print("=" * 50)
    
    subjects = ["Math", "Physics", "Chemistry"]
    levels = ["beginner", "intermediate", "advanced"]
    
    for subject in subjects:
        print(f"\n📚 {subject} Questions:")
        
        for level in levels:
            print(f"\n  🎯 {level.title()} Level:")
            try:
                # Generate 1 question for demo (to avoid long API calls)
                questions = generate_questions(subject, level, 1)
                
                for i, q in enumerate(questions, 1):
                    print(f"    Q{i}: {q['question']}")
                    print(f"    Options: {', '.join(q['options'])}")
                    print(f"    Answer: {q['answer']} - {q['explanation']}")
                    print(f"    Topic: {q.get('topic', 'General')}")
                    
            except Exception as e:
                print(f"    ⚠️  Error generating questions: {e}")

def demo_subcourse_recommendations():
    """Demonstrate subcourse recommendation system"""
    print("\n\n📋 SUBCOURSE RECOMMENDATIONS DEMO")
    print("=" * 50)
    
    # Simulate student performance data
    scenarios = [
        {
            "subject": "Math",
            "level": "beginner",
            "weak_topics": ["algebra", "fractions"],
            "strong_topics": ["geometry"]
        },
        {
            "subject": "Physics", 
            "level": "intermediate",
            "weak_topics": ["waves", "thermodynamics"],
            "strong_topics": ["mechanics"]
        },
        {
            "subject": "Chemistry",
            "level": "advanced",
            "weak_topics": ["organic", "mechanisms"],
            "strong_topics": ["atoms"]
        }
    ]
    
    for scenario in scenarios:
        print(f"\n📊 Student Profile: {scenario['subject']} ({scenario['level']})")
        print(f"   Weak areas: {', '.join(scenario['weak_topics'])}")
        print(f"   Strong areas: {', '.join(scenario['strong_topics'])}")
        
        recommendations = recommend_subcourses(
            scenario['subject'],
            scenario['level'],
            scenario['weak_topics'],
            scenario['strong_topics']
        )
        
        for category, recs in recommendations.items():
            if recs:
                print(f"\n   🎯 {category.title()} Recommendations:")
                for rec in recs:
                    print(f"     • {rec}")

def demo_learning_paths():
    """Demonstrate learning path creation"""
    print("\n\n🛤️  LEARNING PATH DEMO")
    print("=" * 50)
    
    # Create learning paths for different scenarios
    paths = [
        {
            "subject": "Math",
            "current": "beginner",
            "target": "intermediate",
            "focus": ["algebra", "geometry"]
        },
        {
            "subject": "Physics",
            "current": "beginner", 
            "target": "advanced",
            "focus": ["mechanics", "waves"]
        }
    ]
    
    for path_config in paths:
        print(f"\n📈 Learning Path: {path_config['subject']}")
        print(f"   From: {path_config['current']} → To: {path_config['target']}")
        print(f"   Focus: {', '.join(path_config['focus'])}")
        
        path = create_learning_path(
            path_config['subject'],
            path_config['current'],
            path_config['target'],
            path_config['focus']
        )
        
        print(f"\n   📚 Recommended Steps:")
        for i, step in enumerate(path, 1):
            level = step['level'].title()
            topic = step.get('topic', 'General')
            rec = step['recommendation']
            print(f"     {i}. [{level}] {topic}: {rec}")

def demo_video_recommendations():
    """Demonstrate video recommendation system"""
    print("\n\n🎥 VIDEO RECOMMENDATIONS DEMO")
    print("=" * 50)
    
    # Single video recommendations
    print("\n🎯 Single Video Recommendations:")
    topics_to_test = [
        ("Math", "algebra"),
        ("Physics", "mechanics"),
        ("Chemistry", "atoms")
    ]
    
    for subject, topic in topics_to_test:
        video = get_video(subject, topic)
        print(f"\n   📺 {subject} - {topic}:")
        print(f"      Title: {video['title']}")
        print(f"      URL: {video['url']}")
        print(f"      Source: {video['source']}")
    
    # Performance-based video recommendations
    print("\n\n📊 Performance-Based Video Recommendations:")
    weak_topics = ["calculus", "trigonometry"]
    help_videos = get_help_videos("Math", weak_topics, "intermediate")
    
    print(f"   Student needs help with: {', '.join(weak_topics)}")
    print(f"   Recommended videos:")
    for video in help_videos:
        print(f"     • {video['title']}: {video['url']}")
    
    # Video playlist creation
    print("\n\n📋 Learning Playlist:")
    playlist_topics = ["atoms", "bonding", "reactions"]
    playlist = create_video_playlist("Chemistry", playlist_topics, "beginner")
    
    print(f"   Subject: {playlist['subject']} ({playlist['level']} level)")
    print(f"   Topics: {playlist['total_topics']} videos")
    print(f"   Playlist:")
    for video in playlist['videos']:
        print(f"     {video['order']}. {video['title']}")

def demo_complete_workflow():
    """Demonstrate a complete learning workflow"""
    print("\n\n🔄 COMPLETE LEARNING WORKFLOW DEMO")
    print("=" * 50)
    
    # Step 1: Student takes a quiz
    print("\n1️⃣ Student Assessment:")
    print("   Subject: Math, Level: Beginner")
    print("   Generating assessment questions...")
    
    try:
        questions = generate_questions("Math", "beginner", 2)
        print(f"   ✅ Generated {len(questions)} questions")
        for i, q in enumerate(questions, 1):
            print(f"      Q{i}: {q['question'][:50]}...")
    except Exception as e:
        print(f"   ⚠️  Using fallback questions: {e}")
    
    # Step 2: Analyze performance (simulated)
    print("\n2️⃣ Performance Analysis:")
    weak_topics = ["algebra", "fractions"]
    strong_topics = ["geometry"]
    print(f"   Weak areas identified: {', '.join(weak_topics)}")
    print(f"   Strong areas: {', '.join(strong_topics)}")
    
    # Step 3: Generate recommendations
    print("\n3️⃣ Personalized Recommendations:")
    recommendations = recommend_subcourses("Math", "beginner", weak_topics, strong_topics)
    
    print("   📚 Subcourse Recommendations:")
    for category, recs in recommendations.items():
        if recs:
            print(f"     {category.title()}:")
            for rec in recs[:2]:  # Show first 2 recommendations
                print(f"       • {rec}")
    
    # Step 4: Provide video resources
    print("\n4️⃣ Video Resources:")
    help_videos = get_help_videos("Math", weak_topics, "beginner")
    print("   🎥 Recommended Videos:")
    for video in help_videos[:2]:  # Show first 2 videos
        print(f"     • {video['title']}")
        print(f"       {video['url']}")
    
    # Step 5: Create learning path
    print("\n5️⃣ Learning Path:")
    path = create_learning_path("Math", "beginner", "intermediate", weak_topics)
    print("   🛤️  Next Steps:")
    for i, step in enumerate(path[:3], 1):  # Show first 3 steps
        print(f"     {i}. [{step['level'].title()}] {step.get('topic', 'General')}")

def main():
    """Run all demos"""
    print("🚀 AI LEARNING PLATFORM DEMO")
    print("=" * 60)
    print("This demo showcases all AI components of the learning platform.")
    print("Note: Some features require internet connection for Gemini API.")
    print("=" * 60)
    
    try:
        # Run all demo functions
        demo_question_generation()
        demo_subcourse_recommendations()
        demo_learning_paths()
        demo_video_recommendations()
        demo_complete_workflow()
        
        print("\n\n✅ DEMO COMPLETED SUCCESSFULLY!")
        print("=" * 60)
        print("🎯 Next Steps:")
        print("1. Install dependencies: pip install -r requirements.txt")
        print("2. Set up your Gemini API key in config.py")
        print("3. Run tests: python ai/test/test_generate.py")
        print("4. Integrate with your frontend/backend application")
        print("5. Customize prompts and recommendations for your needs")
        
    except KeyboardInterrupt:
        print("\n\n⏹️  Demo interrupted by user.")
    except Exception as e:
        print(f"\n\n❌ Demo failed with error: {e}")
        print("Please check your configuration and try again.")

if __name__ == "__main__":
    main()
