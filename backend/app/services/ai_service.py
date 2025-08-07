"""
AI Service for question generation, recommendations, and video suggestions
Integrates with Google Gemini API
"""

import google.generativeai as genai
import json
import os
import random
import time
import traceback
from typing import List, Dict, Optional
import logging
from ..core.config import settings, VIDEO_RECOMMENDATIONS, SUBCOURSE_RECOMMENDATIONS
from ..models.schemas import Question, VideoRecommendation, LearningStep

# Configure logging
logging.basicConfig(level=getattr(logging, settings.LOG_LEVEL))
logger = logging.getLogger(__name__)

# Configure Gemini API
genai.configure(api_key=settings.GEMINI_API_KEY)

class AIService:
    """Main AI service class"""
    
    def __init__(self):
        self.model = genai.GenerativeModel(settings.GEMINI_MODEL)
        self.video_db = VIDEO_RECOMMENDATIONS
        self.subcourse_db = SUBCOURSE_RECOMMENDATIONS
        self.question_history = []  # Track recent questions to avoid duplicates
        self._load_prompt_templates()
    
    def _load_prompt_templates(self) -> Dict[str, str]:
        """Load prompt templates"""
        # For now, use inline templates. In production, load from files
        self.prompt_templates = {
            "Math": """You are a creative mathematics tutor creating diverse educational questions.
Generate {num} UNIQUE and VARIED multiple-choice questions for Mathematics at the {level} level.
IMPORTANT: Make each question completely different from previous ones. Use different topics, scenarios, and approaches.

Requirements:
- Each question must have exactly 4 options (A, B, C, D)
- Provide the correct answer and detailed explanation
- Focus on {level} level concepts
- Return ONLY valid JSON format

Return format:
[
  {{
    "question": "Question text here",
    "options": ["Option A", "Option B", "Option C", "Option D"],
    "answer": "A",
    "explanation": "Detailed explanation",
    "topic": "specific topic",
    "difficulty": "{level}",
    "subject": "Math"
  }}
]""",
            
            "Physics": """You are a physics educator creating questions.
Generate {num} multiple-choice questions for Physics at the {level} level.

Requirements:
- Each question must have exactly 4 options (A, B, C, D)
- Provide the correct answer and detailed explanation
- Focus on {level} level physics concepts
- Return ONLY valid JSON format

Return format:
[
  {{
    "question": "Question text here",
    "options": ["Option A", "Option B", "Option C", "Option D"],
    "answer": "A",
    "explanation": "Detailed explanation",
    "topic": "specific topic",
    "difficulty": "{level}",
    "subject": "Physics"
  }}
]""",
            
            "Chemistry": """You are a creative chemistry instructor creating diverse educational questions.
Generate {num} UNIQUE and VARIED multiple-choice questions for Chemistry at the {level} level.
IMPORTANT: Make each question completely different from previous ones. Use different topics, scenarios, and approaches.

Requirements:
- Each question must have exactly 4 options (A, B, C, D)
- Provide the correct answer and detailed explanation
- Focus on {level} level chemistry concepts
- Use varied contexts: laboratory experiments, real-world applications, industrial processes
- Include different question types: conceptual, calculation-based, application-based
- Return ONLY valid JSON format

Return format:
[
  {{
    "question": "Question text here",
    "options": ["Option A", "Option B", "Option C", "Option D"],
    "answer": "A",
    "explanation": "Detailed explanation",
    "topic": "specific topic",
    "difficulty": "{level}",
    "subject": "Chemistry"
  }}
]"""
        }
    
    async def generate_questions(
        self,
        subject: str,
        level: str,
        count: int = 5
    ) -> List[Question]:
        """Generate questions using Gemini API with enhanced randomization"""

        logger.info(f"🚀 Starting AI question generation - Subject: {subject}, Level: {level}, Count: {count}")

        try:
            # Log API key status
            api_key_status = "✅ Present" if settings.GEMINI_API_KEY else "❌ Missing"
            logger.info(f"🔑 Gemini API Key Status: {api_key_status}")
            logger.info(f"🤖 Using Model: {settings.GEMINI_MODEL}")

            # Get prompt template
            prompt_template = self.prompt_templates.get(subject, self.prompt_templates["Math"])
            logger.info(f"📝 Using prompt template for: {subject}")

            # Add randomization elements
            random_contexts = self._get_random_contexts(subject, level)
            random_seed = random.randint(1000, 9999)
            timestamp = int(time.time())

            logger.info(f"🎲 Random seed: {random_seed}, Timestamp: {timestamp}")

            # Get recent questions to avoid
            recent_questions = self._get_recent_questions_summary(subject, level)
            logger.info(f"📚 Recent questions to avoid: {len(recent_questions)} items")

            # Get specific topics for variety
            topic_suggestions = self._get_topic_suggestions(subject, level)
            logger.info(f"🎯 Topic suggestions: {topic_suggestions}")

            # Enhanced prompt with strong anti-repetition
            enhanced_prompt = f"""
{prompt_template.format(num=count, level=level, subject=subject)}

🚨 CRITICAL ANTI-REPETITION REQUIREMENTS:
- Session ID: {random_seed}_{timestamp}
- NEVER repeat these recent questions: {recent_questions}
- Use these varied contexts: {random_contexts}
- MUST use different topics from this list: {topic_suggestions}
- Each question MUST cover completely different subtopics
- Vary question types: conceptual, numerical, application-based, comparison
- Use different scenarios and real-world examples
- Change the focus: definitions, calculations, applications, analysis

MANDATORY VARIETY CHECKLIST:
✓ Different subtopics within {subject}
✓ Different question formats (what, how, why, calculate, compare)
✓ Different contexts (lab, industry, daily life, theory)
✓ Different difficulty aspects within {level} level

ABSOLUTE REQUIREMENT: NO two questions should be similar in topic, format, or approach!
Generate {count} COMPLETELY DIFFERENT questions covering {count} DIFFERENT topics!
"""

            logger.info(f"📤 Sending prompt to Gemini API (length: {len(enhanced_prompt)} chars)")
            logger.debug(f"📝 Full prompt: {enhanced_prompt[:500]}...")

            # Generate content with higher temperature for more variety
            generation_config = genai.types.GenerationConfig(
                temperature=min(settings.GEMINI_TEMPERATURE + 0.1, 1.0),  # Slightly higher temperature
                max_output_tokens=settings.GEMINI_MAX_OUTPUT_TOKENS,
                top_p=0.95,  # Add nucleus sampling for more diversity
            )

            logger.info(f"⚙️ Generation config - Temperature: {generation_config.temperature}, Max tokens: {generation_config.max_output_tokens}")

            logger.info("🔄 Calling Gemini API...")
            response = self.model.generate_content(
                enhanced_prompt,
                generation_config=generation_config
            )

            logger.info("✅ Received response from Gemini API")
            logger.info(f"📥 Response length: {len(response.text) if response.text else 0} chars")
            logger.debug(f"📄 Raw response: {response.text[:500] if response.text else 'None'}...")

            # Parse response
            logger.info("🔍 Parsing questions from response...")
            questions = self._parse_questions_response(response.text, subject, level)
            logger.info(f"✅ Successfully parsed {len(questions)} questions")

            # Add to history for future anti-repetition
            self._add_to_history(questions)

            logger.info(f"🎉 Successfully generated {len(questions)} AI questions for {subject} ({level})")
            for i, q in enumerate(questions, 1):
                logger.info(f"  Q{i}: {q.question[:50]}...")

            return questions

        except Exception as e:
            logger.error(f"❌ ERROR in AI question generation: {str(e)}")
            logger.error(f"🔍 Error type: {type(e).__name__}")
            logger.error(f"📍 Traceback: {traceback.format_exc()}")

            # Check specific error types
            if "API_KEY" in str(e).upper():
                logger.error("🔑 API KEY ERROR - Check Gemini API key configuration")
            elif "QUOTA" in str(e).upper() or "RATE" in str(e).upper():
                logger.error("⏰ RATE LIMIT ERROR - API quota exceeded")
            elif "NETWORK" in str(e).upper() or "CONNECTION" in str(e).upper():
                logger.error("🌐 NETWORK ERROR - Check internet connection")
            else:
                logger.error("🤖 GEMINI API ERROR - Unknown issue with AI service")

            logger.warning(f"🔄 Falling back to static questions for {subject} ({level})")
            fallback_questions = self._get_fallback_questions(subject, level, count)
            logger.info(f"📚 Returning {len(fallback_questions)} fallback questions")

            return fallback_questions

    def _get_random_contexts(self, subject: str, level: str) -> str:
        """Get random contexts to add variety to questions"""
        contexts = {
            "Math": {
                "beginner": ["daily shopping", "cooking measurements", "sports scores", "time calculations", "money counting"],
                "intermediate": ["business calculations", "engineering problems", "scientific measurements", "statistical analysis", "geometric designs"],
                "advanced": ["financial modeling", "physics applications", "computer algorithms", "research data", "optimization problems"]
            },
            "Physics": {
                "beginner": ["playground activities", "household items", "weather phenomena", "transportation", "simple machines"],
                "intermediate": ["sports physics", "automotive systems", "electronics", "renewable energy", "medical devices"],
                "advanced": ["space exploration", "quantum computing", "particle accelerators", "advanced materials", "theoretical physics"]
            },
            "Chemistry": {
                "beginner": ["kitchen chemistry", "cleaning products", "food science", "everyday materials", "water treatment"],
                "intermediate": ["pharmaceutical chemistry", "environmental science", "industrial processes", "materials science", "biochemistry"],
                "advanced": ["nanotechnology", "drug development", "advanced synthesis", "catalysis research", "molecular engineering"]
            }
        }

        subject_contexts = contexts.get(subject, contexts["Math"])
        level_contexts = subject_contexts.get(level, subject_contexts["beginner"])

        # Select 2-3 random contexts
        selected = random.sample(level_contexts, min(3, len(level_contexts)))
        return ", ".join(selected)

    def _get_recent_questions_summary(self, subject: str, level: str) -> str:
        """Get summary of recent questions to avoid repetition"""
        # Filter recent questions for same subject/level
        recent = [q for q in self.question_history[-10:]
                 if q.get('subject') == subject and q.get('difficulty') == level]

        if not recent:
            return "None"

        # Create summary of recent topics and question types
        topics = [q.get('topic', 'unknown') for q in recent]
        questions = [q.get('question', '')[:30] + '...' for q in recent]

        return f"Recent topics: {', '.join(set(topics))}. Recent questions: {'; '.join(questions[-3:])}"

    def _add_to_history(self, questions: List[Question]):
        """Add generated questions to history for tracking"""
        for q in questions:
            self.question_history.append({
                'question': q.question,
                'topic': q.topic,
                'subject': q.subject,
                'difficulty': q.difficulty,
                'timestamp': time.time()
            })

        # Keep only last 50 questions
        if len(self.question_history) > 50:
            self.question_history = self.question_history[-50:]

    def _get_topic_suggestions(self, subject: str, level: str) -> str:
        """Get specific topic suggestions for variety"""
        topics = {
            "Math": {
                "beginner": ["basic arithmetic", "fractions", "decimals", "percentages", "simple geometry", "basic algebra", "number patterns", "measurement units"],
                "intermediate": ["linear equations", "quadratic functions", "trigonometry", "statistics", "probability", "coordinate geometry", "logarithms", "sequences"],
                "advanced": ["calculus derivatives", "integration", "complex numbers", "matrices", "differential equations", "vector analysis", "optimization", "series"]
            },
            "Physics": {
                "beginner": ["motion and speed", "forces", "energy types", "simple machines", "heat and temperature", "light properties", "sound waves", "electricity basics"],
                "intermediate": ["momentum", "work and power", "wave properties", "electromagnetic induction", "thermodynamics", "optics", "atomic structure", "radioactivity"],
                "advanced": ["quantum mechanics", "relativity", "particle physics", "nuclear reactions", "electromagnetic fields", "fluid dynamics", "solid state", "astrophysics"]
            },
            "Chemistry": {
                "beginner": ["atomic structure", "periodic table", "chemical bonds", "states of matter", "chemical reactions", "acids and bases", "mixtures", "chemical formulas"],
                "intermediate": ["stoichiometry", "chemical equilibrium", "reaction rates", "electrochemistry", "organic compounds", "thermochemistry", "solutions", "gas laws"],
                "advanced": ["reaction mechanisms", "molecular orbital theory", "advanced organic synthesis", "coordination chemistry", "surface chemistry", "biochemistry", "materials chemistry", "catalysis"]
            }
        }

        subject_topics = topics.get(subject, topics["Math"])
        level_topics = subject_topics.get(level, subject_topics["beginner"])

        # Select random topics
        selected = random.sample(level_topics, min(6, len(level_topics)))
        return ", ".join(selected)
    
    def _parse_questions_response(self, response_text: str, subject: str, level: str) -> List[Question]:
        """Parse Gemini API response"""
        logger.info("🔍 Starting response parsing...")

        try:
            if not response_text:
                logger.error("❌ Empty response from Gemini API")
                return self._get_fallback_questions(subject, level, 1)

            logger.info(f"📝 Raw response preview: {response_text[:200]}...")

            # Clean response
            cleaned_text = response_text.strip()
            original_length = len(cleaned_text)

            if cleaned_text.startswith("```json"):
                cleaned_text = cleaned_text[7:]
                logger.info("🧹 Removed ```json prefix")
            if cleaned_text.startswith("```"):
                cleaned_text = cleaned_text[3:]
                logger.info("🧹 Removed ``` prefix")
            if cleaned_text.endswith("```"):
                cleaned_text = cleaned_text[:-3]
                logger.info("🧹 Removed ``` suffix")

            logger.info(f"🧹 Cleaned text length: {len(cleaned_text)} (was {original_length})")
            logger.debug(f"🧹 Cleaned text preview: {cleaned_text[:300]}...")

            # Parse JSON
            logger.info("📊 Attempting JSON parsing...")
            questions_data = json.loads(cleaned_text)
            logger.info(f"✅ JSON parsed successfully - Found {len(questions_data)} question objects")

            # Convert to Pydantic models
            questions = []
            for i, q_data in enumerate(questions_data, 1):
                logger.info(f"🔍 Validating question {i}: {q_data.get('question', 'No question text')[:50]}...")

                if self._validate_question_data(q_data):
                    q_data["subject"] = subject
                    q_data["difficulty"] = level
                    questions.append(Question(**q_data))
                    logger.info(f"✅ Question {i} validated and added")
                else:
                    logger.warning(f"❌ Question {i} failed validation - skipping")

            logger.info(f"🎉 Successfully parsed {len(questions)} valid questions out of {len(questions_data)} total")
            return questions

        except json.JSONDecodeError as e:
            logger.error(f"❌ JSON DECODE ERROR: {str(e)}")
            logger.error(f"📍 Error at position: {e.pos if hasattr(e, 'pos') else 'unknown'}")
            logger.error(f"📄 Problematic text around error: {cleaned_text[max(0, e.pos-50):e.pos+50] if hasattr(e, 'pos') else cleaned_text[:100]}")
            logger.warning("🔄 Falling back to static questions due to JSON parsing error")
            return self._get_fallback_questions(subject, level, 1)

        except Exception as e:
            logger.error(f"❌ PARSING ERROR: {str(e)}")
            logger.error(f"🔍 Error type: {type(e).__name__}")
            logger.error(f"📍 Traceback: {traceback.format_exc()}")
            logger.warning("🔄 Falling back to static questions due to parsing error")
            return self._get_fallback_questions(subject, level, 1)
    
    def _validate_question_data(self, q_data: Dict) -> bool:
        """Validate question data structure"""
        required_fields = ["question", "options", "answer", "explanation"]

        logger.debug(f"🔍 Validating question data: {list(q_data.keys())}")

        for field in required_fields:
            if field not in q_data:
                logger.warning(f"❌ Missing required field: {field}")
                return False

        if not isinstance(q_data["options"], list):
            logger.warning(f"❌ Options is not a list: {type(q_data['options'])}")
            return False

        if len(q_data["options"]) != 4:
            logger.warning(f"❌ Options count is {len(q_data['options'])}, expected 4")
            return False

        if q_data["answer"] not in ["A", "B", "C", "D"]:
            logger.warning(f"❌ Invalid answer format: {q_data['answer']}")
            return False

        logger.debug("✅ Question data validation passed")
        return True
    
    def _get_fallback_questions(self, subject: str, level: str, count: int) -> List[Question]:
        """Provide fallback questions"""
        logger.warning(f"🔄 USING FALLBACK QUESTIONS - Subject: {subject}, Level: {level}, Count: {count}")
        logger.warning("⚠️  This indicates AI generation failed - check logs above for the root cause")

        fallback_data = {
            "Math": {
                "question": "What is 2 + 2?",
                "options": ["3", "4", "5", "6"],
                "answer": "B",
                "explanation": "2 + 2 equals 4 through basic addition.",
                "topic": "arithmetic"
            },
            "Physics": {
                "question": "What is the unit of force?",
                "options": ["Joule", "Newton", "Watt", "Pascal"],
                "answer": "B",
                "explanation": "Newton is the SI unit of force.",
                "topic": "units"
            },
            "Chemistry": {
                "question": "What is the chemical symbol for water?",
                "options": ["H2O", "CO2", "NaCl", "O2"],
                "answer": "A",
                "explanation": "Water consists of 2 hydrogen and 1 oxygen atom.",
                "topic": "compounds"
            }
        }

        base_data = fallback_data.get(subject, fallback_data["Math"])
        base_data.update({
            "subject": subject,
            "difficulty": level
        })

        logger.info(f"📚 Using fallback question: {base_data['question']}")

        questions = []
        for i in range(min(count, 5)):
            questions.append(Question(**base_data.copy()))
            logger.debug(f"📝 Added fallback question {i+1}")

        logger.warning(f"🔄 Returning {len(questions)} fallback questions (THIS IS NOT AI-GENERATED CONTENT)")
        return questions
    
    def get_subcourse_recommendations(
        self, 
        subject: str, 
        level: str, 
        weak_topics: List[str], 
        strong_topics: List[str] = None
    ) -> Dict[str, List[str]]:
        """Get subcourse recommendations based on performance"""
        
        recommendations = {
            "remedial": [],
            "reinforcement": [],
            "advancement": []
        }
        
        subject_recs = self.subcourse_db.get(subject, {})
        current_level_recs = subject_recs.get(level, {})
        
        # Remedial recommendations for weak topics
        for topic in weak_topics:
            if topic in current_level_recs:
                recommendations["remedial"].append(current_level_recs[topic])
        
        # Reinforcement for strong topics
        if strong_topics:
            for topic in strong_topics:
                if topic in current_level_recs:
                    recommendations["reinforcement"].append(f"Advanced: {current_level_recs[topic]}")
        
        # Advancement recommendations
        if level != "advanced":
            next_level = self._get_next_level(level)
            next_level_recs = subject_recs.get(next_level, {})
            for topic, rec in list(next_level_recs.items())[:3]:
                recommendations["advancement"].append(f"Next Level: {rec}")
        
        return recommendations
    
    def get_video_recommendation(
        self, 
        subject: str, 
        topic: str, 
        level: str = None
    ) -> VideoRecommendation:
        """Get video recommendation for a topic"""
        
        subject_videos = self.video_db.get(subject, {})
        
        if topic in subject_videos:
            return VideoRecommendation(
                topic=topic,
                subject=subject,
                url=subject_videos[topic],
                title=f"{subject} - {topic.replace('_', ' ').title()}",
                source="curated",
                level=level or "general"
            )
        
        # Try similar topic matching
        for available_topic, url in subject_videos.items():
            if topic.lower() in available_topic.lower() or available_topic.lower() in topic.lower():
                return VideoRecommendation(
                    topic=available_topic,
                    subject=subject,
                    url=url,
                    title=f"{subject} - {available_topic.replace('_', ' ').title()}",
                    source="similar_match",
                    level=level or "general",
                    note=f"Similar topic found for '{topic}'"
                )
        
        # Fallback to search recommendation
        return VideoRecommendation(
            topic=topic,
            subject=subject,
            url=f"https://www.youtube.com/results?search_query={subject}+{topic}",
            title=f"Search: {subject} {topic}",
            source="search_recommendation",
            level=level or "general",
            note=f"Search results for {topic} in {subject}"
        )
    
    def get_performance_videos(
        self, 
        subject: str, 
        weak_topics: List[str], 
        level: str = "beginner"
    ) -> List[VideoRecommendation]:
        """Get video recommendations based on performance"""
        
        videos = []
        for topic in weak_topics:
            video = self.get_video_recommendation(subject, topic, level)
            videos.append(video)
        
        return videos
    
    def create_learning_path(
        self, 
        subject: str, 
        current_level: str, 
        target_level: str, 
        focus_topics: List[str] = None
    ) -> List[LearningStep]:
        """Create a learning path"""
        
        levels = ["beginner", "intermediate", "advanced"]
        current_idx = levels.index(current_level)
        target_idx = levels.index(target_level)
        
        path = []
        subject_recs = self.subcourse_db.get(subject, {})
        
        for level_idx in range(current_idx, target_idx + 1):
            level = levels[level_idx]
            level_recs = subject_recs.get(level, {})
            
            if focus_topics:
                for topic in focus_topics:
                    if topic in level_recs:
                        path.append(LearningStep(
                            level=level,
                            topic=topic,
                            recommendation=level_recs[topic]
                        ))
            else:
                for topic, rec in level_recs.items():
                    path.append(LearningStep(
                        level=level,
                        topic=topic,
                        recommendation=rec
                    ))
        
        return path
    
    def _get_next_level(self, current_level: str) -> str:
        """Get the next difficulty level"""
        levels = ["beginner", "intermediate", "advanced"]
        current_idx = levels.index(current_level)
        return levels[min(len(levels) - 1, current_idx + 1)]

# Create global AI service instance
ai_service = AIService()
