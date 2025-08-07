"""
Configuration file for the AI Learning Platform
Contains API keys, settings, and constants
"""

import os

# Gemini API Configuration
GEMINI_API_KEY = "AIzaSyCbP8SJmUBMGSvm8Wk41ISbQL-z2OtL2z8"

# Alternative: Use environment variable for production
# GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "your-default-key-here")

# Supported subjects and difficulty levels
SUBJECTS = ["Math", "Physics", "Chemistry"]
DIFFICULTY_LEVELS = ["beginner", "intermediate", "advanced"]

# Question generation settings
DEFAULT_QUESTION_COUNT = 5
MAX_QUESTION_COUNT = 10
MIN_QUESTION_COUNT = 1

# Model settings
GEMINI_MODEL = "gemini-2.5-flash-lite"
TEMPERATURE = 0.7  # Controls randomness (0.0 = deterministic, 1.0 = very random)
MAX_OUTPUT_TOKENS = 2048

# Prompt file paths
PROMPT_DIR = "ai/prompts"
BASE_PROMPT_FILE = f"{PROMPT_DIR}/base_prompt.txt"
MATH_PROMPT_FILE = f"{PROMPT_DIR}/math_prompt.txt"
PHYSICS_PROMPT_FILE = f"{PROMPT_DIR}/physics_prompt.txt"
CHEMISTRY_PROMPT_FILE = f"{PROMPT_DIR}/chemistry_prompt.txt"

# Video recommendation database (can be expanded)
VIDEO_RECOMMENDATIONS = {
    "Math": {
        "algebra": "https://www.youtube.com/watch?v=NybHckSEQBI",
        "geometry": "https://www.youtube.com/watch?v=Qe6lYlS_QA4",
        "calculus": "https://www.youtube.com/watch?v=WUvTyaaNkzM",
        "statistics": "https://www.youtube.com/watch?v=uhxtUt_-GyM",
        "trigonometry": "https://www.youtube.com/watch?v=yBw67Fb31Cs"
    },
    "Physics": {
        "mechanics": "https://www.youtube.com/watch?v=KfV37YcUuLQ",
        "thermodynamics": "https://www.youtube.com/watch?v=rbSTic_n7_4",
        "electromagnetism": "https://www.youtube.com/watch?v=OHSVu1htYQI",
        "waves": "https://www.youtube.com/watch?v=DovunOxlY1k",
        "quantum": "https://www.youtube.com/watch?v=p7bzE1E5PMY"
    },
    "Chemistry": {
        "atoms": "https://www.youtube.com/watch?v=mY9vF0XAoHk",
        "bonding": "https://www.youtube.com/watch?v=QqjcCvzWwww",
        "reactions": "https://www.youtube.com/watch?v=8RlkzWrAtGE",
        "organic": "https://www.youtube.com/watch?v=GOBNGTABk-s",
        "acids_bases": "https://www.youtube.com/watch?v=Ks5-R4zF7mE"
    }
}

# Subcourse recommendations based on performance tags
SUBCOURSE_RECOMMENDATIONS = {
    "Math": {
        "beginner": {
            "algebra": "Try 'Intro to Algebra Basics' - Master variables and simple equations",
            "fractions": "Review 'Working with Fractions' - Build foundation for advanced math",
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
