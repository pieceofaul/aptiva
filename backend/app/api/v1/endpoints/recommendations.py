"""
Subcourse recommendation endpoints
"""

from fastapi import APIRouter, HTTPException
from typing import List
import logging

from ....models.schemas import (
    SubcourseRecommendationRequest,
    SubcourseRecommendationResponse,
    SubcourseRecommendations,
    LearningPathRequest,
    LearningPathResponse,
    ErrorResponse
)
from ....services.ai_service import ai_service

router = APIRouter()
logger = logging.getLogger(__name__)

@router.post(
    "/subcourses",
    response_model=SubcourseRecommendationResponse,
    responses={
        400: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    },
    summary="Get Subcourse Recommendations",
    description="Get personalized subcourse recommendations based on student performance"
)
async def get_subcourse_recommendations(request: SubcourseRecommendationRequest):
    """
    Get personalized subcourse recommendations based on performance analysis
    
    - **subject**: Subject area (Math, Physics, Chemistry)
    - **level**: Current difficulty level
    - **weak_topics**: List of topics where student needs improvement
    - **strong_topics**: List of topics where student excels (optional)
    
    Returns categorized recommendations:
    - **remedial**: For weak topics at current or lower level
    - **reinforcement**: For strong topics at current level
    - **advancement**: For progression to next level
    """
    try:
        logger.info(f"Getting recommendations for {request.subject} at {request.level} level")
        
        # Validate topics
        if not request.weak_topics:
            raise HTTPException(
                status_code=400,
                detail="At least one weak topic must be provided"
            )
        
        # Get recommendations
        recommendations_dict = ai_service.get_subcourse_recommendations(
            subject=request.subject.value,
            level=request.level.value,
            weak_topics=request.weak_topics,
            strong_topics=request.strong_topics or []
        )
        
        recommendations = SubcourseRecommendations(**recommendations_dict)
        
        logger.info(f"Generated recommendations with {len(recommendations.remedial)} remedial, "
                   f"{len(recommendations.reinforcement)} reinforcement, "
                   f"{len(recommendations.advancement)} advancement items")
        
        return SubcourseRecommendationResponse(
            success=True,
            message="Recommendations generated successfully",
            recommendations=recommendations
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generating recommendations: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )

@router.post(
    "/learning-path",
    response_model=LearningPathResponse,
    responses={
        400: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    },
    summary="Create Learning Path",
    description="Create a structured learning path from current to target difficulty level"
)
async def create_learning_path(request: LearningPathRequest):
    """
    Create a structured learning path for progression
    
    - **subject**: Subject area (Math, Physics, Chemistry)
    - **current_level**: Current difficulty level
    - **target_level**: Target difficulty level (must be higher than current)
    - **focus_topics**: Specific topics to focus on (optional)
    
    Returns a step-by-step learning path with recommendations for each level.
    """
    try:
        logger.info(f"Creating learning path for {request.subject} from {request.current_level} to {request.target_level}")
        
        # Generate learning path
        path_steps = ai_service.create_learning_path(
            subject=request.subject.value,
            current_level=request.current_level.value,
            target_level=request.target_level.value,
            focus_topics=request.focus_topics
        )
        
        if not path_steps:
            raise HTTPException(
                status_code=400,
                detail="Unable to create learning path. Please check your parameters."
            )
        
        logger.info(f"Created learning path with {len(path_steps)} steps")
        
        return LearningPathResponse(
            success=True,
            message=f"Learning path created with {len(path_steps)} steps",
            path=path_steps,
            total_steps=len(path_steps)
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating learning path: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )

@router.get(
    "/topics/{subject}",
    response_model=dict,
    summary="Get Available Topics",
    description="Get available topics for a specific subject and level"
)
async def get_available_topics(subject: str, level: str = None):
    """
    Get available topics for recommendations
    
    - **subject**: Subject area (Math, Physics, Chemistry)
    - **level**: Difficulty level (optional, returns all levels if not specified)
    """
    try:
        from ....core.config import SUBCOURSE_RECOMMENDATIONS
        
        if subject not in SUBCOURSE_RECOMMENDATIONS:
            raise HTTPException(
                status_code=404,
                detail=f"Subject '{subject}' not found"
            )
        
        subject_data = SUBCOURSE_RECOMMENDATIONS[subject]
        
        if level:
            if level not in subject_data:
                raise HTTPException(
                    status_code=404,
                    detail=f"Level '{level}' not found for subject '{subject}'"
                )
            return {level: list(subject_data[level].keys())}
        
        # Return all levels
        result = {}
        for lvl, topics in subject_data.items():
            result[lvl] = list(topics.keys())
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting topics: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )
