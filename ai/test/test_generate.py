"""
Test module for the AI Learning Platform components
Tests question generation, subcourse recommendations, and video recommendations
"""

import sys
import os
import unittest
from unittest.mock import patch, MagicMock

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Import modules to test
from logic.generate_question import QuestionGenerator, generate_questions
from logic.recommend_subcourse import SubcourseRecommender, recommend_subcourses
from logic.get_video_recommendation import VideoRecommender, get_video

class TestQuestionGenerator(unittest.TestCase):
    """Test cases for question generation functionality"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.generator = QuestionGenerator()
    
    def test_valid_subjects_and_levels(self):
        """Test that valid subjects and levels are accepted"""
        valid_subjects = ["Math", "Physics", "Chemistry"]
        valid_levels = ["beginner", "intermediate", "advanced"]
        
        for subject in valid_subjects:
            for level in valid_levels:
                # This should not raise an exception
                try:
                    # Use fallback questions for testing without API calls
                    questions = self.generator._get_fallback_questions(subject, level, 1)
                    self.assertIsInstance(questions, list)
                    self.assertGreater(len(questions), 0)
                except Exception as e:
                    self.fail(f"Valid subject {subject} and level {level} raised exception: {e}")
    
    def test_invalid_subject(self):
        """Test that invalid subjects raise ValueError"""
        with self.assertRaises(ValueError):
            self.generator.generate_questions("InvalidSubject", "beginner", 1)
    
    def test_invalid_level(self):
        """Test that invalid levels raise ValueError"""
        with self.assertRaises(ValueError):
            self.generator.generate_questions("Math", "invalid_level", 1)
    
    def test_invalid_question_count(self):
        """Test that invalid question counts raise ValueError"""
        with self.assertRaises(ValueError):
            self.generator.generate_questions("Math", "beginner", 0)
        
        with self.assertRaises(ValueError):
            self.generator.generate_questions("Math", "beginner", 15)
    
    def test_question_validation(self):
        """Test question validation logic"""
        # Valid question
        valid_question = {
            "question": "What is 2+2?",
            "options": ["3", "4", "5", "6"],
            "answer": "B",
            "explanation": "2+2=4"
        }
        self.assertTrue(self.generator._validate_question(valid_question))
        
        # Invalid question - missing field
        invalid_question = {
            "question": "What is 2+2?",
            "options": ["3", "4", "5", "6"],
            "answer": "B"
            # Missing explanation
        }
        self.assertFalse(self.generator._validate_question(invalid_question))
        
        # Invalid question - wrong number of options
        invalid_options = {
            "question": "What is 2+2?",
            "options": ["3", "4"],  # Only 2 options
            "answer": "B",
            "explanation": "2+2=4"
        }
        self.assertFalse(self.generator._validate_question(invalid_options))
        
        # Invalid question - invalid answer
        invalid_answer = {
            "question": "What is 2+2?",
            "options": ["3", "4", "5", "6"],
            "answer": "E",  # Invalid answer choice
            "explanation": "2+2=4"
        }
        self.assertFalse(self.generator._validate_question(invalid_answer))
    
    def test_fallback_questions(self):
        """Test fallback question generation"""
        fallback = self.generator._get_fallback_questions("Math", "beginner", 1)
        
        self.assertIsInstance(fallback, list)
        self.assertEqual(len(fallback), 1)
        self.assertIn("subject", fallback[0])
        self.assertIn("difficulty", fallback[0])
        self.assertEqual(fallback[0]["subject"], "Math")
        self.assertEqual(fallback[0]["difficulty"], "beginner")

class TestSubcourseRecommender(unittest.TestCase):
    """Test cases for subcourse recommendation functionality"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.recommender = SubcourseRecommender()
    
    def test_performance_recommendations(self):
        """Test performance-based recommendations"""
        weak_topics = ["algebra", "fractions"]
        strong_topics = ["geometry"]
        
        recommendations = self.recommender.recommend_by_performance(
            "Math", "beginner", weak_topics, strong_topics
        )
        
        self.assertIsInstance(recommendations, dict)
        self.assertIn("remedial", recommendations)
        self.assertIn("reinforcement", recommendations)
        self.assertIn("advancement", recommendations)
        
        # Should have remedial recommendations for weak topics
        self.assertGreater(len(recommendations["remedial"]), 0)
    
    def test_topic_recommendations(self):
        """Test topic-specific recommendations"""
        recommendations = self.recommender.recommend_by_topic("Math", "beginner", "algebra")
        
        self.assertIsInstance(recommendations, list)
        # Should find at least one recommendation for algebra
        self.assertGreater(len(recommendations), 0)
    
    def test_learning_path(self):
        """Test learning path generation"""
        path = self.recommender.get_learning_path("Math", "beginner", "advanced")
        
        self.assertIsInstance(path, list)
        self.assertGreater(len(path), 0)
        
        # Check that path contains proper structure
        for step in path:
            self.assertIn("level", step)
            self.assertIn("recommendation", step)
    
    def test_level_progression(self):
        """Test level progression logic"""
        self.assertEqual(self.recommender._get_lower_level("intermediate"), "beginner")
        self.assertEqual(self.recommender._get_higher_level("beginner"), "intermediate")
        self.assertEqual(self.recommender._get_lower_level("beginner"), "beginner")  # Should stay at beginner
        self.assertEqual(self.recommender._get_higher_level("advanced"), "advanced")  # Should stay at advanced

class TestVideoRecommender(unittest.TestCase):
    """Test cases for video recommendation functionality"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.recommender = VideoRecommender()
    
    def test_video_by_topic(self):
        """Test getting video by topic"""
        video = self.recommender.get_video_by_topic("Math", "algebra")
        
        self.assertIsInstance(video, dict)
        self.assertIn("subject", video)
        self.assertIn("topic", video)
        self.assertIn("url", video)
        self.assertEqual(video["subject"], "Math")
    
    def test_performance_based_videos(self):
        """Test performance-based video recommendations"""
        weak_topics = ["algebra", "calculus"]
        videos = self.recommender.get_videos_by_performance("Math", weak_topics)
        
        self.assertIsInstance(videos, list)
        self.assertGreater(len(videos), 0)
        
        for video in videos:
            self.assertIn("subject", video)
            self.assertIn("url", video)
    
    def test_learning_playlist(self):
        """Test learning playlist creation"""
        topics = ["algebra", "geometry", "calculus"]
        playlist = self.recommender.get_learning_playlist("Math", topics)
        
        self.assertIsInstance(playlist, dict)
        self.assertIn("subject", playlist)
        self.assertIn("videos", playlist)
        self.assertEqual(playlist["subject"], "Math")
        self.assertIsInstance(playlist["videos"], list)
    
    def test_video_search(self):
        """Test video search functionality"""
        results = self.recommender.search_videos("algebra", "Math", max_results=3)
        
        self.assertIsInstance(results, list)
        self.assertLessEqual(len(results), 3)
        
        for result in results:
            self.assertIn("subject", result)
            self.assertIn("url", result)

class TestIntegration(unittest.TestCase):
    """Integration tests for the complete AI system"""
    
    def test_complete_workflow(self):
        """Test a complete learning workflow"""
        # 1. Generate questions
        generator = QuestionGenerator()
        questions = generator._get_fallback_questions("Math", "beginner", 2)
        
        self.assertEqual(len(questions), 2)
        
        # 2. Simulate poor performance on algebra
        weak_topics = ["algebra"]
        
        # 3. Get subcourse recommendations
        recommender = SubcourseRecommender()
        subcourse_recs = recommender.recommend_by_performance("Math", "beginner", weak_topics)
        
        self.assertIn("remedial", subcourse_recs)
        
        # 4. Get video recommendations
        video_recommender = VideoRecommender()
        video_recs = video_recommender.get_videos_by_performance("Math", weak_topics)
        
        self.assertGreater(len(video_recs), 0)
    
    def test_convenience_functions(self):
        """Test convenience functions work correctly"""
        # Test question generation convenience function
        questions = generate_questions.__defaults__  # Check if function exists
        
        # Test subcourse recommendation convenience function
        recs = recommend_subcourses("Math", "beginner", ["algebra"])
        self.assertIsInstance(recs, dict)
        
        # Test video recommendation convenience function
        video = get_video("Math", "algebra")
        self.assertIsInstance(video, dict)

def run_tests():
    """Run all tests and return results"""
    # Create test suite
    test_suite = unittest.TestSuite()
    
    # Add test cases
    test_classes = [
        TestQuestionGenerator,
        TestSubcourseRecommender,
        TestVideoRecommender,
        TestIntegration
    ]
    
    for test_class in test_classes:
        tests = unittest.TestLoader().loadTestsFromTestCase(test_class)
        test_suite.addTests(tests)
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(test_suite)
    
    return result

if __name__ == "__main__":
    print("Running AI Learning Platform Tests...")
    print("=" * 50)
    
    result = run_tests()
    
    print("\n" + "=" * 50)
    print(f"Tests run: {result.testsRun}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    
    if result.failures:
        print("\nFailures:")
        for test, traceback in result.failures:
            print(f"  - {test}: {traceback}")
    
    if result.errors:
        print("\nErrors:")
        for test, traceback in result.errors:
            print(f"  - {test}: {traceback}")
    
    if result.wasSuccessful():
        print("\n✅ All tests passed!")
    else:
        print("\n❌ Some tests failed. Please check the output above.")
