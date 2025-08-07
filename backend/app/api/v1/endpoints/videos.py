"""
Video recommendation endpoints
"""

from fastapi import APIRouter, HTTPException
from typing import List
import logging

from ....models.schemas import (
    VideoRecommendationRequest,
    VideoRecommendationResponse,
    PerformanceVideoRequest,
    PerformanceVideoResponse,
    VideoRecommendation,
    ErrorResponse
)
from ....services.ai_service import ai_service

router = APIRouter()
logger = logging.getLogger(__name__)

@router.post(
    "/recommend",
    response_model=VideoRecommendationResponse,
    responses={
        400: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    },
    summary="Get Video Recommendation",
    description="Get a video recommendation for a specific topic"
)
async def get_video_recommendation(request: VideoRecommendationRequest):
    """
    Get a video recommendation for a specific topic
    
    - **subject**: Subject area (Math, Physics, Chemistry)
    - **topic**: Specific topic to find videos for
    - **level**: Difficulty level (optional)
    
    Returns a curated video recommendation with URL, title, and source information.
    """
    try:
        logger.info(f"Getting video recommendation for {request.subject} - {request.topic}")
        
        # Get video recommendation
        video = ai_service.get_video_recommendation(
            subject=request.subject.value,
            topic=request.topic,
            level=request.level.value if request.level else None
        )
        
        logger.info(f"Found video recommendation: {video.title}")
        
        return VideoRecommendationResponse(
            success=True,
            message="Video recommendation found",
            video=video
        )
        
    except Exception as e:
        logger.error(f"Error getting video recommendation: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )

@router.post(
    "/performance-based",
    response_model=PerformanceVideoResponse,
    responses={
        400: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    },
    summary="Get Performance-Based Videos",
    description="Get video recommendations based on student performance analysis"
)
async def get_performance_based_videos(request: PerformanceVideoRequest):
    """
    Get video recommendations based on performance analysis
    
    - **subject**: Subject area (Math, Physics, Chemistry)
    - **weak_topics**: List of topics where student needs improvement
    - **level**: Difficulty level for recommendations
    
    Returns a list of video recommendations tailored to help with weak areas.
    """
    try:
        logger.info(f"Getting performance-based videos for {request.subject} - weak topics: {request.weak_topics}")
        
        # Validate topics
        if not request.weak_topics:
            raise HTTPException(
                status_code=400,
                detail="At least one weak topic must be provided"
            )
        
        # Get video recommendations
        videos = ai_service.get_performance_videos(
            subject=request.subject.value,
            weak_topics=request.weak_topics,
            level=request.level.value
        )
        
        logger.info(f"Found {len(videos)} video recommendations")
        
        return PerformanceVideoResponse(
            success=True,
            message=f"Found {len(videos)} video recommendations",
            videos=videos,
            total_count=len(videos)
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting performance-based videos: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )

@router.get(
    "/available-topics/{subject}",
    response_model=List[str],
    summary="Get Available Video Topics",
    description="Get list of topics that have curated video recommendations"
)
async def get_available_video_topics(subject: str):
    """
    Get list of topics that have curated video recommendations
    
    - **subject**: Subject area (Math, Physics, Chemistry)
    
    Returns a list of topics with available video content.
    """
    try:
        from ....core.config import VIDEO_RECOMMENDATIONS
        
        if subject not in VIDEO_RECOMMENDATIONS:
            raise HTTPException(
                status_code=404,
                detail=f"Subject '{subject}' not found"
            )
        
        topics = list(VIDEO_RECOMMENDATIONS[subject].keys())
        logger.info(f"Found {len(topics)} video topics for {subject}")
        
        return topics
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting video topics: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )

@router.get(
    "/search/{subject}",
    response_model=List[VideoRecommendation],
    summary="Search Videos",
    description="Search for videos by topic within a subject"
)
async def search_videos(subject: str, query: str, max_results: int = 5):
    """
    Search for videos by topic within a subject
    
    - **subject**: Subject area (Math, Physics, Chemistry)
    - **query**: Search query for topics
    - **max_results**: Maximum number of results to return (default: 5)
    
    Returns a list of video recommendations matching the search query.
    """
    try:
        from ....core.config import VIDEO_RECOMMENDATIONS
        
        if subject not in VIDEO_RECOMMENDATIONS:
            raise HTTPException(
                status_code=404,
                detail=f"Subject '{subject}' not found"
            )
        
        # Simple search implementation
        results = []
        query_lower = query.lower()
        subject_videos = VIDEO_RECOMMENDATIONS[subject]
        
        for topic, url in subject_videos.items():
            if query_lower in topic.lower().replace('_', ' '):
                video = VideoRecommendation(
                    topic=topic,
                    subject=subject,
                    url=url,
                    title=f"{subject} - {topic.replace('_', ' ').title()}",
                    source="search_result",
                    level="general"
                )
                results.append(video)
                
                if len(results) >= max_results:
                    break
        
        logger.info(f"Found {len(results)} video search results for '{query}' in {subject}")
        
        return results
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error searching videos: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )

@router.get(
    "/all/{subject}",
    response_model=List[VideoRecommendation],
    summary="Get All Videos for Subject",
    description="Get all available video recommendations for a subject"
)
async def get_all_videos_for_subject(subject: str):
    """
    Get all available video recommendations for a subject
    
    - **subject**: Subject area (Math, Physics, Chemistry)
    
    Returns all curated video recommendations for the specified subject.
    """
    try:
        from ....core.config import VIDEO_RECOMMENDATIONS
        
        if subject not in VIDEO_RECOMMENDATIONS:
            raise HTTPException(
                status_code=404,
                detail=f"Subject '{subject}' not found"
            )
        
        videos = []
        subject_videos = VIDEO_RECOMMENDATIONS[subject]
        
        for topic, url in subject_videos.items():
            video = VideoRecommendation(
                topic=topic,
                subject=subject,
                url=url,
                title=f"{subject} - {topic.replace('_', ' ').title()}",
                source="curated",
                level="general"
            )
            videos.append(video)
        
        logger.info(f"Retrieved {len(videos)} videos for {subject}")
        
        return videos
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting all videos: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )
