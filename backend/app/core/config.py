"""
Configuration settings for the AI Learning Platform API
"""

import os
from typing import List
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    """Application settings"""
    
    # API Settings
    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "AI Learning Platform"
    VERSION: str = "1.0.0"
    DESCRIPTION: str = "AI-powered educational platform with personalized questions and recommendations"
    
    # Server Settings
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    DEBUG: bool = True
    
    # CORS Settings
    BACKEND_CORS_ORIGINS: List[str] = [
        "http://localhost:3000",  # React default
        "http://localhost:3001",  # Alternative React port
        "http://localhost:3002",  # Current React port
        "http://localhost:5173",  # Vite default
        "http://localhost:8080",  # Vue default
        "http://127.0.0.1:3000",
        "http://127.0.0.1:3002",  # Current React port
        "http://127.0.0.1:5173",
    ]
    
    # Gemini API Configuration
    GEMINI_API_KEY: str = "AIzaSyCbP8SJmUBMGSvm8Wk41ISbQL-z2OtL2z8"
    GEMINI_MODEL: str = "gemini-2.5-flash-lite"
    GEMINI_TEMPERATURE: float = 0.9  # Increased for more randomness
    GEMINI_MAX_OUTPUT_TOKENS: int = 2048
    
    # Educational Settings
    SUPPORTED_SUBJECTS: List[str] = ["Math", "Physics", "Chemistry"]
    DIFFICULTY_LEVELS: List[str] = ["beginner", "intermediate", "advanced"]
    DEFAULT_QUESTION_COUNT: int = 5
    MAX_QUESTION_COUNT: int = 10
    MIN_QUESTION_COUNT: int = 1
    
    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = 60
    
    # Logging
    LOG_LEVEL: str = "INFO"
    
    class Config:
        env_file = ".env"
        case_sensitive = True

# Create global settings instance
settings = Settings()

# Video recommendations database
VIDEO_RECOMMENDATIONS = {
    "Math": {
        "algebra": "https://www.youtube.com/watch?v=NybHckSEQBI",
        "geometry": "https://www.youtube.com/watch?v=Qe6lYlS_QA4",
        "calculus": "https://www.youtube.com/watch?v=WUvTyaaNkzM",
        "statistics": "https://www.youtube.com/watch?v=uhxtUt_-GyM",
        "trigonometry": "https://www.youtube.com/watch?v=yBw67Fb31Cs",
        "fractions": "https://www.youtube.com/watch?v=uK9UjpF2h8E",
        "functions": "https://www.youtube.com/watch?v=52tpYl2tTqk"
    },
    "Physics": {
        "mechanics": "https://www.youtube.com/watch?v=KfV37YcUuLQ",
        "thermodynamics": "https://www.youtube.com/watch?v=rbSTic_n7_4",
        "electromagnetism": "https://www.youtube.com/watch?v=OHSVu1htYQI",
        "waves": "https://www.youtube.com/watch?v=DovunOxlY1k",
        "quantum": "https://www.youtube.com/watch?v=p7bzE1E5PMY",
        "motion": "https://www.youtube.com/watch?v=ZM8ECpBuQYE",
        "forces": "https://www.youtube.com/watch?v=fo_pmp5rtzo",
        "energy": "https://www.youtube.com/watch?v=w4QFJb9a8vo"
    },
    "Chemistry": {
        "atoms": "https://www.youtube.com/watch?v=mY9vF0XAoHk",
        "bonding": "https://www.youtube.com/watch?v=QqjcCvzWwww",
        "reactions": "https://www.youtube.com/watch?v=8RlkzWrAtGE",
        "organic": "https://www.youtube.com/watch?v=GOBNGTABk-s",
        "acids_bases": "https://www.youtube.com/watch?v=Ks5-R4zF7mE",
        "periodic_table": "https://www.youtube.com/watch?v=rz4Dd1I_fX0",
        "stoichiometry": "https://www.youtube.com/watch?v=UL1jmJaUkaQ"
    }
}

# Subcourse recommendations
SUBCOURSE_RECOMMENDATIONS = {
    "Math": {
        "beginner": {
            "algebra": "Master 'Intro to Algebra Basics' - Learn variables and simple equations",
            "fractions": "Complete 'Working with Fractions' - Build foundation for advanced math",
            "geometry": "Start with 'Basic Shapes and Areas' - Visual math fundamentals",
            "arithmetic": "Practice 'Number Operations' - Strengthen calculation skills"
        },
        "intermediate": {
            "calculus": "Try 'Derivatives Simplified' - Introduction to rate of change",
            "trigonometry": "Explore 'Triangles and Circles' - Essential for advanced math",
            "statistics": "Learn 'Data Analysis Basics' - Real-world math applications",
            "functions": "Master 'Function Fundamentals' - Key to advanced mathematics"
        },
        "advanced": {
            "calculus": "Advanced 'Integration Techniques' - Master complex calculations",
            "linear_algebra": "Study 'Matrix Operations' - Foundation for many fields",
            "differential_equations": "Tackle 'Dynamic Systems' - Real-world modeling"
        }
    },
    "Physics": {
        "beginner": {
            "motion": "Start with 'Objects in Motion' - Basic kinematics concepts",
            "forces": "Learn 'Push and Pull' - Newton's laws simplified",
            "energy": "Understand 'Energy Basics' - Potential and kinetic energy",
            "electricity": "Explore 'Simple Circuits' - Basic electrical concepts"
        },
        "intermediate": {
            "waves": "Study 'Wave Properties' - Sound and light fundamentals",
            "thermodynamics": "Learn 'Heat and Temperature' - Energy transfer concepts",
            "magnetism": "Explore 'Magnetic Fields' - Electromagnetic interactions",
            "optics": "Master 'Light and Lenses' - Vision and optical instruments"
        },
        "advanced": {
            "quantum": "Dive into 'Quantum Mechanics Basics' - Modern physics foundation",
            "relativity": "Study 'Space and Time' - Einstein's revolutionary ideas",
            "particle_physics": "Explore 'Subatomic World' - Fundamental particles"
        }
    },
    "Chemistry": {
        "beginner": {
            "atoms": "Start with 'Atomic Structure' - Building blocks of matter",
            "periodic_table": "Master 'Element Organization' - Chemical property patterns",
            "bonding": "Learn 'How Atoms Connect' - Chemical bond formation",
            "reactions": "Understand 'Chemical Changes' - Reaction basics"
        },
        "intermediate": {
            "stoichiometry": "Practice 'Chemical Calculations' - Quantitative chemistry",
            "equilibrium": "Study 'Chemical Balance' - Reaction equilibrium concepts",
            "acids_bases": "Master 'pH and Reactions' - Acid-base chemistry",
            "organic": "Explore 'Carbon Chemistry' - Organic compound basics"
        },
        "advanced": {
            "mechanisms": "Study 'Reaction Pathways' - How reactions occur",
            "thermochemistry": "Master 'Energy in Reactions' - Chemical thermodynamics",
            "kinetics": "Understand 'Reaction Rates' - Speed of chemical processes"
        }
    }
}
