"""
Question Generation Module using Google Gemini API
Generates educational questions for Math, Physics, and Chemistry
"""

import google.generativeai as genai
import json
import os
from typing import List, Dict, Optional
import sys

# Add parent directory to path to import config
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import (
    GEMINI_API_KEY, GEMINI_MODEL, TEMPERATURE, MAX_OUTPUT_TOKENS,
    SUBJECTS, DIFFICULTY_LEVELS, DEFAULT_QUESTION_COUNT,
    MATH_PROMPT_FILE, PHYSICS_PROMPT_FILE, CHEMISTRY_PROMPT_FILE
)

# Configure Gemini API
genai.configure(api_key=GEMINI_API_KEY)

class QuestionGenerator:
    """Main class for generating educational questions using Gemini API"""
    
    def __init__(self):
        self.model = genai.GenerativeModel(GEMINI_MODEL)
        self.prompt_templates = self._load_prompt_templates()
    
    def _load_prompt_templates(self) -> Dict[str, str]:
        """Load prompt templates from files"""
        templates = {}
        prompt_files = {
            "Math": MATH_PROMPT_FILE,
            "Physics": PHYSICS_PROMPT_FILE,
            "Chemistry": CHEMISTRY_PROMPT_FILE
        }
        
        for subject, file_path in prompt_files.items():
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    templates[subject] = f.read()
            except FileNotFoundError:
                print(f"Warning: Prompt file not found for {subject}: {file_path}")
                templates[subject] = self._get_default_prompt()
        
        return templates
    
    def _get_default_prompt(self) -> str:
        """Default prompt template if files are not found"""
        return """Generate {num} multiple-choice questions for {subject} at the {level} level.
        Return only valid JSON format:
        [
          {
            "question": "Question text",
            "options": ["A", "B", "C", "D"],
            "answer": "A",
            "explanation": "Explanation",
            "topic": "topic",
            "difficulty": "{level}",
            "subject": "{subject}"
          }
        ]"""
    
    def generate_questions(
        self, 
        subject: str, 
        level: str, 
        num: int = DEFAULT_QUESTION_COUNT,
        question_type: str = "multiple-choice"
    ) -> List[Dict]:
        """
        Generate questions using Gemini API
        
        Args:
            subject: Subject name (Math, Physics, Chemistry)
            level: Difficulty level (beginner, intermediate, advanced)
            num: Number of questions to generate
            question_type: Type of questions (default: multiple-choice)
        
        Returns:
            List of question dictionaries
        """
        
        # Validate inputs
        if subject not in SUBJECTS:
            raise ValueError(f"Subject must be one of: {SUBJECTS}")
        
        if level not in DIFFICULTY_LEVELS:
            raise ValueError(f"Level must be one of: {DIFFICULTY_LEVELS}")
        
        if num < 1 or num > 10:
            raise ValueError("Number of questions must be between 1 and 10")
        
        try:
            # Get appropriate prompt template
            prompt_template = self.prompt_templates.get(subject, self._get_default_prompt())
            
            # Format the prompt
            formatted_prompt = prompt_template.format(
                num=num,
                subject=subject,
                level=level,
                question_type=question_type
            )
            
            # Generate content using Gemini
            response = self.model.generate_content(
                formatted_prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=TEMPERATURE,
                    max_output_tokens=MAX_OUTPUT_TOKENS,
                )
            )
            
            # Parse the response
            questions = self._parse_response(response.text, subject, level)
            return questions
            
        except Exception as e:
            print(f"Error generating questions: {str(e)}")
            return self._get_fallback_questions(subject, level, num)
    
    def _parse_response(self, response_text: str, subject: str, level: str) -> List[Dict]:
        """Parse Gemini API response and extract questions"""
        try:
            # Clean the response text
            cleaned_text = response_text.strip()
            
            # Remove any markdown code blocks if present
            if cleaned_text.startswith("```json"):
                cleaned_text = cleaned_text[7:]
            if cleaned_text.startswith("```"):
                cleaned_text = cleaned_text[3:]
            if cleaned_text.endswith("```"):
                cleaned_text = cleaned_text[:-3]
            
            # Parse JSON
            questions = json.loads(cleaned_text)
            
            # Validate and enhance each question
            validated_questions = []
            for q in questions:
                if self._validate_question(q):
                    # Ensure required fields are present
                    q["subject"] = subject
                    q["difficulty"] = level
                    if "topic" not in q:
                        q["topic"] = "general"
                    validated_questions.append(q)
            
            return validated_questions
            
        except json.JSONDecodeError as e:
            print(f"JSON parsing error: {e}")
            print(f"Response text: {response_text[:200]}...")
            return self._get_fallback_questions(subject, level, 1)
        except Exception as e:
            print(f"Error parsing response: {e}")
            return self._get_fallback_questions(subject, level, 1)
    
    def _validate_question(self, question: Dict) -> bool:
        """Validate that a question has all required fields"""
        required_fields = ["question", "options", "answer", "explanation"]
        
        for field in required_fields:
            if field not in question:
                return False
        
        # Check that options is a list with 4 items
        if not isinstance(question["options"], list) or len(question["options"]) != 4:
            return False
        
        # Check that answer is one of A, B, C, D
        if question["answer"] not in ["A", "B", "C", "D"]:
            return False
        
        return True
    
    def _get_fallback_questions(self, subject: str, level: str, num: int) -> List[Dict]:
        """Provide fallback questions if API fails"""
        fallback_questions = {
            "Math": {
                "beginner": {
                    "question": "What is 2 + 2?",
                    "options": ["3", "4", "5", "6"],
                    "answer": "B",
                    "explanation": "2 + 2 equals 4 through basic addition.",
                    "topic": "arithmetic"
                }
            },
            "Physics": {
                "beginner": {
                    "question": "What is the unit of force?",
                    "options": ["Joule", "Newton", "Watt", "Pascal"],
                    "answer": "B",
                    "explanation": "Newton is the SI unit of force, named after Isaac Newton.",
                    "topic": "units"
                }
            },
            "Chemistry": {
                "beginner": {
                    "question": "What is the chemical symbol for water?",
                    "options": ["H2O", "CO2", "NaCl", "O2"],
                    "answer": "A",
                    "explanation": "Water consists of 2 hydrogen atoms and 1 oxygen atom, hence H2O.",
                    "topic": "compounds"
                }
            }
        }
        
        base_question = fallback_questions.get(subject, {}).get(level, fallback_questions["Math"]["beginner"])
        base_question["subject"] = subject
        base_question["difficulty"] = level

        # Return the requested number of questions (up to a reasonable limit)
        return [base_question.copy()] * min(num, 5)

# Convenience function for direct usage
def generate_questions(subject: str, level: str, num: int = DEFAULT_QUESTION_COUNT) -> List[Dict]:
    """
    Convenience function to generate questions
    
    Args:
        subject: Subject name (Math, Physics, Chemistry)
        level: Difficulty level (beginner, intermediate, advanced)
        num: Number of questions to generate
    
    Returns:
        List of question dictionaries
    """
    generator = QuestionGenerator()
    return generator.generate_questions(subject, level, num)

# Example usage
if __name__ == "__main__":
    # Test the question generator
    print("Testing Question Generator...")
    
    # Generate sample questions
    test_cases = [
        ("Math", "beginner", 2),
        ("Physics", "intermediate", 1),
        ("Chemistry", "advanced", 1)
    ]
    
    for subject, level, count in test_cases:
        print(f"\n--- {subject} ({level}) ---")
        try:
            questions = generate_questions(subject, level, count)
            for i, q in enumerate(questions, 1):
                print(f"Q{i}: {q['question']}")
                print(f"Answer: {q['answer']} - {q['explanation']}")
        except Exception as e:
            print(f"Error: {e}")
