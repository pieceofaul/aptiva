"""
API v1 router
"""

from fastapi import APIRouter

from .endpoints import questions, recommendations, videos, auth

api_router = APIRouter()

# Include all endpoint routers
api_router.include_router(
    questions.router,
    prefix="/questions",
    tags=["Questions"],
)

api_router.include_router(
    recommendations.router,
    prefix="/recommendations",
    tags=["Recommendations"],
)

api_router.include_router(
    videos.router,
    prefix="/videos",
    tags=["Videos"],
)

api_router.include_router(
    auth.router,
    prefix="/auth",
    tags=["Authentication"],
)
