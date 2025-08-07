"""
Subcourse Recommendation Module
Provides personalized learning path recommendations based on performance and topics
"""

import sys
import os
from typing import List, Dict, Optional, Tuple

# Add parent directory to path to import config
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import SUBCOURSE_RECOMMENDATIONS, SUBJECTS, DIFFICULTY_LEVELS

class SubcourseRecommender:
    """Main class for generating subcourse recommendations"""
    
    def __init__(self):
        self.recommendations = SUBCOURSE_RECOMMENDATIONS
    
    def recommend_by_performance(
        self, 
        subject: str, 
        level: str, 
        weak_topics: List[str], 
        strong_topics: List[str] = None
    ) -> Dict[str, List[str]]:
        """
        Recommend subcourses based on performance analysis
        
        Args:
            subject: Subject name (Math, Physics, Chemistry)
            level: Current difficulty level
            weak_topics: List of topics where student performed poorly
            strong_topics: List of topics where student performed well
        
        Returns:
            Dictionary with recommendations categorized by type
        """
        
        if subject not in SUBJECTS:
            raise ValueError(f"Subject must be one of: {SUBJECTS}")
        
        if level not in DIFFICULTY_LEVELS:
            raise ValueError(f"Level must be one of: {DIFFICULTY_LEVELS}")
        
        recommendations = {
            "remedial": [],  # For weak topics at current or lower level
            "reinforcement": [],  # For strong topics at current level
            "advancement": []  # For progression to next level
        }
        
        # Get recommendations for weak topics (remedial work)
        if weak_topics:
            recommendations["remedial"] = self._get_remedial_recommendations(
                subject, level, weak_topics
            )
        
        # Get reinforcement recommendations for strong topics
        if strong_topics:
            recommendations["reinforcement"] = self._get_reinforcement_recommendations(
                subject, level, strong_topics
            )
        
        # Get advancement recommendations
        recommendations["advancement"] = self._get_advancement_recommendations(
            subject, level
        )
        
        return recommendations
    
    def _get_remedial_recommendations(
        self, 
        subject: str, 
        level: str, 
        weak_topics: List[str]
    ) -> List[str]:
        """Get recommendations for weak topics"""
        remedial_recs = []
        
        # First, try current level recommendations
        current_level_recs = self.recommendations.get(subject, {}).get(level, {})
        
        for topic in weak_topics:
            if topic in current_level_recs:
                remedial_recs.append(current_level_recs[topic])
        
        # If current level doesn't have recommendations, try lower level
        if not remedial_recs and level != "beginner":
            lower_level = self._get_lower_level(level)
            lower_level_recs = self.recommendations.get(subject, {}).get(lower_level, {})
            
            for topic in weak_topics:
                if topic in lower_level_recs:
                    remedial_recs.append(f"Foundation: {lower_level_recs[topic]}")
        
        return remedial_recs
    
    def _get_reinforcement_recommendations(
        self, 
        subject: str, 
        level: str, 
        strong_topics: List[str]
    ) -> List[str]:
        """Get recommendations to reinforce strong topics"""
        reinforcement_recs = []
        
        current_level_recs = self.recommendations.get(subject, {}).get(level, {})
        
        for topic in strong_topics:
            if topic in current_level_recs:
                reinforcement_recs.append(f"Advanced: {current_level_recs[topic]}")
        
        return reinforcement_recs
    
    def _get_advancement_recommendations(self, subject: str, level: str) -> List[str]:
        """Get recommendations for advancing to next level"""
        advancement_recs = []
        
        if level != "advanced":
            next_level = self._get_higher_level(level)
            next_level_recs = self.recommendations.get(subject, {}).get(next_level, {})
            
            # Get a few recommendations from the next level
            for topic, rec in list(next_level_recs.items())[:3]:
                advancement_recs.append(f"Next Level: {rec}")
        
        return advancement_recs
    
    def _get_lower_level(self, current_level: str) -> str:
        """Get the lower difficulty level"""
        level_order = ["beginner", "intermediate", "advanced"]
        current_index = level_order.index(current_level)
        return level_order[max(0, current_index - 1)]
    
    def _get_higher_level(self, current_level: str) -> str:
        """Get the higher difficulty level"""
        level_order = ["beginner", "intermediate", "advanced"]
        current_index = level_order.index(current_level)
        return level_order[min(len(level_order) - 1, current_index + 1)]
    
    def recommend_by_topic(self, subject: str, level: str, topic: str) -> List[str]:
        """
        Get specific recommendations for a particular topic
        
        Args:
            subject: Subject name
            level: Difficulty level
            topic: Specific topic to get recommendations for
        
        Returns:
            List of recommendations for the topic
        """
        
        if subject not in SUBJECTS:
            raise ValueError(f"Subject must be one of: {SUBJECTS}")
        
        if level not in DIFFICULTY_LEVELS:
            raise ValueError(f"Level must be one of: {DIFFICULTY_LEVELS}")
        
        recommendations = []
        
        # Check current level
        current_recs = self.recommendations.get(subject, {}).get(level, {})
        if topic in current_recs:
            recommendations.append(current_recs[topic])
        
        # Check other levels for the same topic
        for other_level in DIFFICULTY_LEVELS:
            if other_level != level:
                other_recs = self.recommendations.get(subject, {}).get(other_level, {})
                if topic in other_recs:
                    recommendations.append(f"{other_level.title()}: {other_recs[topic]}")
        
        return recommendations
    
    def get_learning_path(
        self, 
        subject: str, 
        current_level: str, 
        target_level: str,
        focus_topics: List[str] = None
    ) -> List[Dict[str, str]]:
        """
        Generate a complete learning path from current to target level
        
        Args:
            subject: Subject name
            current_level: Current difficulty level
            target_level: Target difficulty level
            focus_topics: Specific topics to focus on (optional)
        
        Returns:
            List of learning steps with level and recommendation
        """
        
        if subject not in SUBJECTS:
            raise ValueError(f"Subject must be one of: {SUBJECTS}")
        
        level_order = ["beginner", "intermediate", "advanced"]
        current_index = level_order.index(current_level)
        target_index = level_order.index(target_level)
        
        if target_index <= current_index:
            return [{"level": current_level, "recommendation": "You're already at or above the target level!"}]
        
        learning_path = []
        
        # Generate path from current to target level
        for level_idx in range(current_index, target_index + 1):
            level = level_order[level_idx]
            level_recs = self.recommendations.get(subject, {}).get(level, {})
            
            if focus_topics:
                # Focus on specific topics
                for topic in focus_topics:
                    if topic in level_recs:
                        learning_path.append({
                            "level": level,
                            "topic": topic,
                            "recommendation": level_recs[topic]
                        })
            else:
                # Include all recommendations for the level
                for topic, rec in level_recs.items():
                    learning_path.append({
                        "level": level,
                        "topic": topic,
                        "recommendation": rec
                    })
        
        return learning_path

# Convenience functions for direct usage
def recommend_subcourses(
    subject: str, 
    level: str, 
    weak_topics: List[str], 
    strong_topics: List[str] = None
) -> Dict[str, List[str]]:
    """
    Convenience function to get subcourse recommendations
    
    Args:
        subject: Subject name
        level: Difficulty level
        weak_topics: Topics where student needs improvement
        strong_topics: Topics where student excels
    
    Returns:
        Dictionary with categorized recommendations
    """
    recommender = SubcourseRecommender()
    return recommender.recommend_by_performance(subject, level, weak_topics, strong_topics)

def get_topic_recommendations(subject: str, level: str, topic: str) -> List[str]:
    """
    Convenience function to get recommendations for a specific topic
    """
    recommender = SubcourseRecommender()
    return recommender.recommend_by_topic(subject, level, topic)

def create_learning_path(
    subject: str, 
    current_level: str, 
    target_level: str, 
    focus_topics: List[str] = None
) -> List[Dict[str, str]]:
    """
    Convenience function to create a learning path
    """
    recommender = SubcourseRecommender()
    return recommender.get_learning_path(subject, current_level, target_level, focus_topics)

# Example usage
if __name__ == "__main__":
    print("Testing Subcourse Recommender...")
    
    # Test performance-based recommendations
    print("\n--- Performance-based Recommendations ---")
    weak_topics = ["algebra", "fractions"]
    strong_topics = ["geometry"]
    
    recommendations = recommend_subcourses("Math", "beginner", weak_topics, strong_topics)
    
    for category, recs in recommendations.items():
        print(f"\n{category.title()}:")
        for rec in recs:
            print(f"  - {rec}")
    
    # Test topic-specific recommendations
    print("\n--- Topic-specific Recommendations ---")
    topic_recs = get_topic_recommendations("Physics", "intermediate", "waves")
    for rec in topic_recs:
        print(f"  - {rec}")
    
    # Test learning path
    print("\n--- Learning Path ---")
    path = create_learning_path("Chemistry", "beginner", "advanced", ["atoms", "bonding"])
    for step in path:
        print(f"  {step['level'].title()}: {step.get('topic', 'General')} - {step['recommendation']}")
