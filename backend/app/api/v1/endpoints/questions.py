"""
Question generation endpoints
"""

from fastapi import APIRouter, HTTPException, Depends
from typing import List
import logging

from ....models.schemas import (
    QuestionGenerationRequest,
    QuestionGenerationResponse,
    Question,
    ErrorResponse
)
from ....services.ai_service import ai_service
from ....core.config import settings

router = APIRouter()
logger = logging.getLogger(__name__)

@router.post(
    "/generate",
    response_model=QuestionGenerationResponse,
    responses={
        400: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    },
    summary="Generate Questions",
    description="Generate educational questions using AI for specified subject and difficulty level"
)
async def generate_questions(request: QuestionGenerationRequest):
    """
    Generate educational questions using Gemini AI
    
    - **subject**: Subject area (Math, Physics, Chemistry)
    - **level**: Difficulty level (beginner, intermediate, advanced)
    - **count**: Number of questions to generate (1-10)
    - **question_type**: Type of questions (default: multiple-choice)
    
    Returns a list of generated questions with options, answers, and explanations.
    """
    try:
        logger.info(f"Generating {request.count} {request.subject} questions at {request.level} level")
        
        # Validate count
        if request.count < settings.MIN_QUESTION_COUNT or request.count > settings.MAX_QUESTION_COUNT:
            raise HTTPException(
                status_code=400,
                detail=f"Question count must be between {settings.MIN_QUESTION_COUNT} and {settings.MAX_QUESTION_COUNT}"
            )
        
        # Generate questions
        questions = await ai_service.generate_questions(
            subject=request.subject.value,
            level=request.level.value,
            count=request.count
        )
        
        if not questions:
            raise HTTPException(
                status_code=500,
                detail="Failed to generate questions. Please try again."
            )
        
        logger.info(f"Successfully generated {len(questions)} questions")
        
        return QuestionGenerationResponse(
            success=True,
            message=f"Successfully generated {len(questions)} questions",
            questions=questions,
            total_count=len(questions)
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generating questions: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )

@router.get(
    "/subjects",
    response_model=List[str],
    summary="Get Supported Subjects",
    description="Get list of supported subjects for question generation"
)
async def get_supported_subjects():
    """Get list of supported subjects"""
    return settings.SUPPORTED_SUBJECTS

@router.get(
    "/levels",
    response_model=List[str],
    summary="Get Difficulty Levels",
    description="Get list of supported difficulty levels"
)
async def get_difficulty_levels():
    """Get list of supported difficulty levels"""
    return settings.DIFFICULTY_LEVELS

@router.get(
    "/limits",
    response_model=dict,
    summary="Get Generation Limits",
    description="Get limits for question generation"
)
async def get_generation_limits():
    """Get generation limits and settings"""
    return {
        "min_questions": settings.MIN_QUESTION_COUNT,
        "max_questions": settings.MAX_QUESTION_COUNT,
        "default_questions": settings.DEFAULT_QUESTION_COUNT,
        "supported_subjects": settings.SUPPORTED_SUBJECTS,
        "difficulty_levels": settings.DIFFICULTY_LEVELS
    }
