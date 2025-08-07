"""
Video Recommendation Module
Provides educational video recommendations based on subject, topic, and difficulty level
"""

import sys
import os
from typing import List, Dict, Optional, Tuple
import random

# Add parent directory to path to import config
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import VIDEO_RECOMMENDATIONS, SUBJECTS, DIFFICULTY_LEVELS

class VideoRecommender:
    """Main class for generating video recommendations"""
    
    def __init__(self):
        self.video_database = VIDEO_RECOMMENDATIONS
        self.backup_channels = {
            "Math": [
                "Khan Academy",
                "Professor Leonard",
                "3Blue1Brown",
                "PatrickJMT",
                "Organic Chemistry Tutor"
            ],
            "Physics": [
                "Khan Academy",
                "Michel van Biezen",
                "Physics Girl",
                "MinutePhysics",
                "Veritasium"
            ],
            "Chemistry": [
                "Khan Academy",
                "Crash Course Chemistry",
                "Professor Dave Explains",
                "Tyler DeWitt",
                "The Organic Chemistry Tutor"
            ]
        }
    
    def get_video_by_topic(
        self, 
        subject: str, 
        topic: str, 
        level: str = None
    ) -> Dict[str, str]:
        """
        Get video recommendation for a specific topic
        
        Args:
            subject: Subject name (Math, Physics, Chemistry)
            topic: Specific topic to find videos for
            level: Difficulty level (optional, for future filtering)
        
        Returns:
            Dictionary with video information
        """
        
        if subject not in SUBJECTS:
            raise ValueError(f"Subject must be one of: {SUBJECTS}")
        
        # Get direct topic match
        subject_videos = self.video_database.get(subject, {})
        
        if topic in subject_videos:
            return {
                "topic": topic,
                "subject": subject,
                "url": subject_videos[topic],
                "title": f"{subject} - {topic.replace('_', ' ').title()}",
                "source": "curated",
                "level": level or "general"
            }
        
        # Try fuzzy matching for similar topics
        similar_video = self._find_similar_topic(subject, topic)
        if similar_video:
            return similar_video
        
        # Return general subject recommendation
        return self._get_general_recommendation(subject, topic, level)
    
    def get_videos_by_performance(
        self, 
        subject: str, 
        weak_topics: List[str], 
        level: str = "beginner"
    ) -> List[Dict[str, str]]:
        """
        Get video recommendations based on performance analysis
        
        Args:
            subject: Subject name
            weak_topics: List of topics where student needs help
            level: Difficulty level for recommendations
        
        Returns:
            List of video recommendations
        """
        
        recommendations = []
        
        for topic in weak_topics:
            video_rec = self.get_video_by_topic(subject, topic, level)
            if video_rec:
                recommendations.append(video_rec)
        
        # If no specific videos found, add general subject videos
        if not recommendations:
            general_videos = self._get_subject_playlist(subject, level)
            recommendations.extend(general_videos)
        
        return recommendations
    
    def get_learning_playlist(
        self, 
        subject: str, 
        topics: List[str], 
        level: str = "beginner"
    ) -> Dict[str, List[Dict[str, str]]]:
        """
        Create a structured learning playlist for multiple topics
        
        Args:
            subject: Subject name
            topics: List of topics to include
            level: Difficulty level
        
        Returns:
            Dictionary with organized playlist
        """
        
        playlist = {
            "subject": subject,
            "level": level,
            "total_topics": len(topics),
            "videos": []
        }
        
        for i, topic in enumerate(topics, 1):
            video_rec = self.get_video_by_topic(subject, topic, level)
            if video_rec:
                video_rec["order"] = i
                video_rec["progress_percentage"] = 0
                playlist["videos"].append(video_rec)
        
        return playlist
    
    def _find_similar_topic(self, subject: str, topic: str) -> Optional[Dict[str, str]]:
        """Find videos for similar topics using keyword matching"""
        
        subject_videos = self.video_database.get(subject, {})
        topic_lower = topic.lower()
        
        # Try partial matching
        for available_topic, url in subject_videos.items():
            available_lower = available_topic.lower()
            
            # Check if topics share common words
            topic_words = set(topic_lower.replace('_', ' ').split())
            available_words = set(available_lower.replace('_', ' ').split())
            
            if topic_words.intersection(available_words):
                return {
                    "topic": available_topic,
                    "subject": subject,
                    "url": url,
                    "title": f"{subject} - {available_topic.replace('_', ' ').title()}",
                    "source": "similar_match",
                    "original_topic": topic,
                    "level": "general"
                }
        
        return None
    
    def _get_general_recommendation(
        self, 
        subject: str, 
        topic: str, 
        level: str = None
    ) -> Dict[str, str]:
        """Get a general recommendation when specific topic not found"""
        
        # Get a random video from the subject
        subject_videos = self.video_database.get(subject, {})
        
        if subject_videos:
            random_topic = random.choice(list(subject_videos.keys()))
            return {
                "topic": random_topic,
                "subject": subject,
                "url": subject_videos[random_topic],
                "title": f"{subject} - {random_topic.replace('_', ' ').title()}",
                "source": "general_recommendation",
                "requested_topic": topic,
                "level": level or "general",
                "note": f"Specific topic '{topic}' not found. Here's a related {subject} video."
            }
        
        # Fallback to channel recommendation
        channels = self.backup_channels.get(subject, ["Khan Academy"])
        recommended_channel = random.choice(channels)
        
        return {
            "topic": topic,
            "subject": subject,
            "url": f"https://www.youtube.com/results?search_query={recommended_channel}+{subject}+{topic}",
            "title": f"Search: {recommended_channel} - {subject} {topic}",
            "source": "search_recommendation",
            "channel": recommended_channel,
            "level": level or "general",
            "note": f"Search results for {topic} from {recommended_channel}"
        }
    
    def _get_subject_playlist(self, subject: str, level: str) -> List[Dict[str, str]]:
        """Get a general playlist for a subject"""
        
        subject_videos = self.video_database.get(subject, {})
        playlist = []
        
        for topic, url in subject_videos.items():
            playlist.append({
                "topic": topic,
                "subject": subject,
                "url": url,
                "title": f"{subject} - {topic.replace('_', ' ').title()}",
                "source": "subject_playlist",
                "level": level
            })
        
        return playlist
    
    def search_videos(
        self, 
        query: str, 
        subject: str = None, 
        max_results: int = 5
    ) -> List[Dict[str, str]]:
        """
        Search for videos based on a query
        
        Args:
            query: Search query
            subject: Optional subject filter
            max_results: Maximum number of results
        
        Returns:
            List of search results
        """
        
        results = []
        query_lower = query.lower()
        
        # Search in specific subject if provided
        if subject and subject in self.video_database:
            subject_videos = self.video_database[subject]
            
            for topic, url in subject_videos.items():
                if query_lower in topic.lower().replace('_', ' '):
                    results.append({
                        "topic": topic,
                        "subject": subject,
                        "url": url,
                        "title": f"{subject} - {topic.replace('_', ' ').title()}",
                        "source": "search_result",
                        "relevance": "high"
                    })
        else:
            # Search across all subjects
            for subj, videos in self.video_database.items():
                for topic, url in videos.items():
                    if query_lower in topic.lower().replace('_', ' ') or query_lower in subj.lower():
                        results.append({
                            "topic": topic,
                            "subject": subj,
                            "url": url,
                            "title": f"{subj} - {topic.replace('_', ' ').title()}",
                            "source": "search_result",
                            "relevance": "medium"
                        })
        
        return results[:max_results]

# Convenience functions for direct usage
def get_video(subject: str, topic: str, level: str = None) -> Dict[str, str]:
    """
    Convenience function to get a video recommendation
    
    Args:
        subject: Subject name
        topic: Topic to find video for
        level: Difficulty level (optional)
    
    Returns:
        Video recommendation dictionary
    """
    recommender = VideoRecommender()
    return recommender.get_video_by_topic(subject, topic, level)

def get_help_videos(subject: str, weak_topics: List[str], level: str = "beginner") -> List[Dict[str, str]]:
    """
    Convenience function to get videos for topics that need improvement
    """
    recommender = VideoRecommender()
    return recommender.get_videos_by_performance(subject, weak_topics, level)

def create_video_playlist(subject: str, topics: List[str], level: str = "beginner") -> Dict[str, List[Dict[str, str]]]:
    """
    Convenience function to create a learning playlist
    """
    recommender = VideoRecommender()
    return recommender.get_learning_playlist(subject, topics, level)

# Example usage
if __name__ == "__main__":
    print("Testing Video Recommender...")
    
    # Test single video recommendation
    print("\n--- Single Video Recommendation ---")
    video = get_video("Math", "algebra", "beginner")
    print(f"Topic: {video['topic']}")
    print(f"URL: {video['url']}")
    print(f"Source: {video['source']}")
    
    # Test performance-based recommendations
    print("\n--- Performance-based Video Recommendations ---")
    weak_topics = ["calculus", "trigonometry"]
    help_videos = get_help_videos("Math", weak_topics, "intermediate")
    
    for video in help_videos:
        print(f"  - {video['title']}: {video['url']}")
    
    # Test playlist creation
    print("\n--- Learning Playlist ---")
    topics = ["atoms", "bonding", "reactions"]
    playlist = create_video_playlist("Chemistry", topics, "beginner")
    
    print(f"Playlist for {playlist['subject']} ({playlist['level']} level):")
    for video in playlist['videos']:
        print(f"  {video['order']}. {video['title']}")
    
    # Test search functionality
    print("\n--- Video Search ---")
    recommender = VideoRecommender()
    search_results = recommender.search_videos("quantum", max_results=3)
    
    for result in search_results:
        print(f"  - {result['title']} ({result['subject']})")
