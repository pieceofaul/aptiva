"""
Pydantic models for API request/response validation
"""

from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field, validator
from enum import Enum

# Enums for validation
class SubjectEnum(str, Enum):
    MATH = "Math"
    PHYSICS = "Physics"
    CHEMISTRY = "Chemistry"

class DifficultyEnum(str, Enum):
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"

class AnswerEnum(str, Enum):
    A = "A"
    B = "B"
    C = "C"
    D = "D"

# Base Models
class BaseResponse(BaseModel):
    """Base response model"""
    success: bool = True
    message: str = "Operation completed successfully"

# Question Generation Models
class QuestionGenerationRequest(BaseModel):
    """Request model for question generation"""
    subject: SubjectEnum = Field(..., description="Subject for question generation")
    level: DifficultyEnum = Field(..., description="Difficulty level")
    count: int = Field(default=5, ge=1, le=10, description="Number of questions to generate")
    question_type: str = Field(default="multiple-choice", description="Type of questions")
    
    class Config:
        schema_extra = {
            "example": {
                "subject": "Math",
                "level": "beginner",
                "count": 3,
                "question_type": "multiple-choice"
            }
        }

class Question(BaseModel):
    """Individual question model"""
    question: str = Field(..., description="The question text")
    options: List[str] = Field(..., min_items=4, max_items=4, description="Four answer options")
    answer: AnswerEnum = Field(..., description="Correct answer (A, B, C, or D)")
    explanation: str = Field(..., description="Explanation of the correct answer")
    topic: str = Field(..., description="Specific topic being tested")
    difficulty: DifficultyEnum = Field(..., description="Difficulty level")
    subject: SubjectEnum = Field(..., description="Subject area")
    
    @validator('options')
    def validate_options_length(cls, v):
        if len(v) != 4:
            raise ValueError('Must have exactly 4 options')
        return v
    
    class Config:
        schema_extra = {
            "example": {
                "question": "What is 2 + 2?",
                "options": ["3", "4", "5", "6"],
                "answer": "B",
                "explanation": "2 + 2 equals 4 through basic addition",
                "topic": "arithmetic",
                "difficulty": "beginner",
                "subject": "Math"
            }
        }

class QuestionGenerationResponse(BaseResponse):
    """Response model for question generation"""
    questions: List[Question] = Field(..., description="Generated questions")
    total_count: int = Field(..., description="Total number of questions generated")
    
    class Config:
        schema_extra = {
            "example": {
                "success": True,
                "message": "Questions generated successfully",
                "questions": [
                    {
                        "question": "What is 2 + 2?",
                        "options": ["3", "4", "5", "6"],
                        "answer": "B",
                        "explanation": "2 + 2 equals 4 through basic addition",
                        "topic": "arithmetic",
                        "difficulty": "beginner",
                        "subject": "Math"
                    }
                ],
                "total_count": 1
            }
        }

# Subcourse Recommendation Models
class SubcourseRecommendationRequest(BaseModel):
    """Request model for subcourse recommendations"""
    subject: SubjectEnum = Field(..., description="Subject area")
    level: DifficultyEnum = Field(..., description="Current difficulty level")
    weak_topics: List[str] = Field(..., min_items=1, description="Topics where student needs improvement")
    strong_topics: Optional[List[str]] = Field(default=[], description="Topics where student excels")
    
    class Config:
        schema_extra = {
            "example": {
                "subject": "Math",
                "level": "beginner",
                "weak_topics": ["algebra", "fractions"],
                "strong_topics": ["geometry"]
            }
        }

class SubcourseRecommendations(BaseModel):
    """Subcourse recommendations by category"""
    remedial: List[str] = Field(default=[], description="Recommendations for weak topics")
    reinforcement: List[str] = Field(default=[], description="Recommendations for strong topics")
    advancement: List[str] = Field(default=[], description="Recommendations for next level")

class SubcourseRecommendationResponse(BaseResponse):
    """Response model for subcourse recommendations"""
    recommendations: SubcourseRecommendations = Field(..., description="Categorized recommendations")
    
    class Config:
        schema_extra = {
            "example": {
                "success": True,
                "message": "Recommendations generated successfully",
                "recommendations": {
                    "remedial": ["Master 'Intro to Algebra Basics' - Learn variables and simple equations"],
                    "reinforcement": ["Advanced: Start with 'Basic Shapes and Areas' - Visual math fundamentals"],
                    "advancement": ["Next Level: Try 'Derivatives Simplified' - Introduction to rate of change"]
                }
            }
        }

# Video Recommendation Models
class VideoRecommendationRequest(BaseModel):
    """Request model for video recommendations"""
    subject: SubjectEnum = Field(..., description="Subject area")
    topic: str = Field(..., description="Specific topic")
    level: Optional[DifficultyEnum] = Field(default=None, description="Difficulty level (optional)")
    
    class Config:
        schema_extra = {
            "example": {
                "subject": "Math",
                "topic": "algebra",
                "level": "beginner"
            }
        }

class VideoRecommendation(BaseModel):
    """Individual video recommendation"""
    topic: str = Field(..., description="Video topic")
    subject: SubjectEnum = Field(..., description="Subject area")
    url: str = Field(..., description="Video URL")
    title: str = Field(..., description="Video title")
    source: str = Field(..., description="Source of recommendation")
    level: str = Field(default="general", description="Difficulty level")
    note: Optional[str] = Field(default=None, description="Additional notes")
    
    class Config:
        schema_extra = {
            "example": {
                "topic": "algebra",
                "subject": "Math",
                "url": "https://www.youtube.com/watch?v=NybHckSEQBI",
                "title": "Math - Algebra",
                "source": "curated",
                "level": "beginner"
            }
        }

class VideoRecommendationResponse(BaseResponse):
    """Response model for video recommendations"""
    video: VideoRecommendation = Field(..., description="Video recommendation")
    
    class Config:
        schema_extra = {
            "example": {
                "success": True,
                "message": "Video recommendation found",
                "video": {
                    "topic": "algebra",
                    "subject": "Math",
                    "url": "https://www.youtube.com/watch?v=NybHckSEQBI",
                    "title": "Math - Algebra",
                    "source": "curated",
                    "level": "beginner"
                }
            }
        }

# Performance-based Video Recommendations
class PerformanceVideoRequest(BaseModel):
    """Request model for performance-based video recommendations"""
    subject: SubjectEnum = Field(..., description="Subject area")
    weak_topics: List[str] = Field(..., min_items=1, description="Topics needing improvement")
    level: DifficultyEnum = Field(default=DifficultyEnum.BEGINNER, description="Difficulty level")
    
    class Config:
        schema_extra = {
            "example": {
                "subject": "Physics",
                "weak_topics": ["waves", "thermodynamics"],
                "level": "intermediate"
            }
        }

class PerformanceVideoResponse(BaseResponse):
    """Response model for performance-based video recommendations"""
    videos: List[VideoRecommendation] = Field(..., description="List of video recommendations")
    total_count: int = Field(..., description="Total number of videos recommended")

# Learning Path Models
class LearningPathRequest(BaseModel):
    """Request model for learning path creation"""
    subject: SubjectEnum = Field(..., description="Subject area")
    current_level: DifficultyEnum = Field(..., description="Current difficulty level")
    target_level: DifficultyEnum = Field(..., description="Target difficulty level")
    focus_topics: Optional[List[str]] = Field(default=None, description="Specific topics to focus on")
    
    @validator('target_level')
    def validate_target_level(cls, v, values):
        if 'current_level' in values:
            levels = ["beginner", "intermediate", "advanced"]
            current_idx = levels.index(values['current_level'])
            target_idx = levels.index(v)
            if target_idx <= current_idx:
                raise ValueError('Target level must be higher than current level')
        return v
    
    class Config:
        schema_extra = {
            "example": {
                "subject": "Chemistry",
                "current_level": "beginner",
                "target_level": "advanced",
                "focus_topics": ["atoms", "bonding"]
            }
        }

class LearningStep(BaseModel):
    """Individual learning step"""
    level: DifficultyEnum = Field(..., description="Difficulty level for this step")
    topic: str = Field(..., description="Topic to study")
    recommendation: str = Field(..., description="Specific recommendation")

class LearningPathResponse(BaseResponse):
    """Response model for learning path"""
    path: List[LearningStep] = Field(..., description="Learning path steps")
    total_steps: int = Field(..., description="Total number of steps")

# Error Models
class ErrorResponse(BaseModel):
    """Error response model"""
    success: bool = False
    message: str = Field(..., description="Error message")
    error_code: Optional[str] = Field(default=None, description="Error code")
    details: Optional[Dict[str, Any]] = Field(default=None, description="Additional error details")
    
    class Config:
        schema_extra = {
            "example": {
                "success": False,
                "message": "Invalid subject provided",
                "error_code": "VALIDATION_ERROR",
                "details": {"field": "subject", "value": "InvalidSubject"}
            }
        }
