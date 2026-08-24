import json
import os
import re
from typing import Dict, Any, List, Optional
from core.schemas import (
    AIPlanGenerationResponse,
    SubjectInput,
    TopicInput,
    QuizGenerationResponse,
    QuizQuestionItem,
    FlashcardItem,
)


class AIClient:
    """Unified AI client supporting Gemini, OpenAI, and Offline Heuristics."""

    def __init__(self, provider: str = "auto", api_key: Optional[str] = None):
        self.provider = provider.lower()
        self.api_key = api_key or os.environ.get("GEMINI_API_KEY") or os.environ.get("OPENAI_API_KEY")

        # Auto-detect provider if auto
        if self.provider == "auto":
            if os.environ.get("GEMINI_API_KEY") or (self.api_key and self.api_key.startswith("AIza")):
                self.provider = "gemini"
            elif os.environ.get("OPENAI_API_KEY") or (self.api_key and self.api_key.startswith("sk-")):
                self.provider = "openai"
            else:
                self.provider = "offline"

    def is_online(self) -> bool:
        return self.provider in ["gemini", "openai"] and bool(self.api_key)

    def generate_plan_from_text(
        self,
        goal_description: str,
        syllabus_text: str,
        target_days: int = 30,
        daily_hours: float = 3.0,
    ) -> AIPlanGenerationResponse:
        """Decompose syllabus into structured subjects and topics."""
        if self.provider == "gemini" and self.api_key:
            try:
                return self._generate_plan_gemini(goal_description, syllabus_text, target_days, daily_hours)
            except Exception as e:
                print(f"[AIClient] Gemini call failed: {e}. Falling back to offline heuristic.")

        if self.provider == "openai" and self.api_key:
            try:
                return self._generate_plan_openai(goal_description, syllabus_text, target_days, daily_hours)
            except Exception as e:
                print(f"[AIClient] OpenAI call failed: {e}. Falling back to offline heuristic.")

        return self._generate_plan_offline(goal_description, syllabus_text, target_days, daily_hours)

    def generate_quiz(
        self,
        topic_title: str,
        subject_name: str,
        topic_description: str = "",
        num_questions: int = 5,
    ) -> QuizGenerationResponse:
        """Generate active recall quiz questions."""
        if self.provider == "gemini" and self.api_key:
            try:
                return self._generate_quiz_gemini(topic_title, subject_name, topic_description, num_questions)
            except Exception as e:
                print(f"[AIClient] Gemini quiz failed: {e}. Falling back to offline generator.")

        if self.provider == "openai" and self.api_key:
            try:
                return self._generate_quiz_openai(topic_title, subject_name, topic_description, num_questions)
            except Exception as e:
                print(f"[AIClient] OpenAI quiz failed: {e}. Falling back to offline generator.")

        return self._generate_quiz_offline(topic_title, subject_name, num_questions)

    def generate_flashcards(
        self,
        topic_title: str,
        subject_name: str,
        topic_description: str = "",
        num_cards: int = 5,
    ) -> List[FlashcardItem]:
        """Generate active recall flashcards."""
        if self.provider == "gemini" and self.api_key:
            try:
                return self._generate_flashcards_gemini(topic_title, subject_name, topic_description, num_cards)
            except Exception as e:
                print(f"[AIClient] Gemini flashcards failed: {e}. Falling back to offline.")

        if self.provider == "openai" and self.api_key:
            try:
                return self._generate_flashcards_openai(topic_title, subject_name, topic_description, num_cards)
            except Exception as e:
                print(f"[AIClient] OpenAI flashcards failed: {e}. Falling back to offline.")

        return self._generate_flashcards_offline(topic_title, subject_name, num_cards)

    # ==========================================
    # Gemini Integrations
    # ==========================================
    def _generate_plan_gemini(
        self, goal: str, syllabus: str, target_days: int, daily_hours: float
    ) -> AIPlanGenerationResponse:
        import google.generativeai as genai

        genai.configure(api_key=self.api_key)
        model = genai.GenerativeModel("gemini-1.5-flash")

        prompt = f"""
You are an expert AI Study Planner and Academic Coach.
Goal: {goal}
Target duration: {target_days} days, studying {daily_hours} hours per day.
Input Syllabus / Notes:
{syllabus}

Deconstruct the syllabus into logical subjects/modules and concrete, digestible 30-90 minute study topics.
Rate each topic's difficulty (1 to 5) and estimated duration in minutes. Assign subject priority (1=Low, 2=Medium, 3=High).

Respond ONLY with valid JSON matching this schema:
{{
  "title": "Concise Plan Title",
  "summary": "Brief 2-sentence roadmap strategy",
  "tips": ["Tip 1", "Tip 2", "Tip 3"],
  "subjects": [
    {{
      "name": "Subject Name",
      "color": "#4F46E5",
      "priority": 3,
      "description": "Short module description",
      "topics": [
        {{
          "title": "Topic Title",
          "description": "What to master in this session",
          "estimated_minutes": 60,
          "difficulty": 3
        }}
      ]
    }}
  ]
}}
"""
        response = model.generate_content(prompt)
        text = self._clean_json_response(response.text)
        data = json.loads(text)
        return AIPlanGenerationResponse(**data)

    def _generate_quiz_gemini(
        self, topic: str, subject: str, description: str, num_questions: int
    ) -> QuizGenerationResponse:
        import google.generativeai as genai

        genai.configure(api_key=self.api_key)
        model = genai.GenerativeModel("gemini-1.5-flash")

        prompt = f"""
Generate an active recall multiple-choice quiz for the topic: '{topic}' in Subject: '{subject}'.
Description / Context: {description}
Number of questions: {num_questions}

Respond ONLY with valid JSON matching this schema:
{{
  "title": "{topic} Mastery Quiz",
  "topic": "{topic}",
  "questions": [
    {{
      "question": "Question text here?",
      "options": ["Option A", "Option B", "Option C", "Option D"],
      "correct_answer": "Option A",
      "explanation": "Why Option A is correct",
      "topic": "{topic}"
    }}
  ]
}}
"""
        response = model.generate_content(prompt)
        text = self._clean_json_response(response.text)
        data = json.loads(text)
        return QuizGenerationResponse(**data)

    def _generate_flashcards_gemini(
        self, topic: str, subject: str, description: str, num_cards: int
    ) -> List[FlashcardItem]:
        import google.generativeai as genai

        genai.configure(api_key=self.api_key)
        model = genai.GenerativeModel("gemini-1.5-flash")

        prompt = f"""
Create {num_cards} high-yield active-recall flashcards for '{topic}' ({subject}).
Respond ONLY with a valid JSON list:
[
  {{
    "front": "Key concept / Question?",
    "back": "Clear, concise answer and explanation",
    "topic": "{topic}",
    "subject": "{subject}"
  }}
]
"""
        response = model.generate_content(prompt)
        text = self._clean_json_response(response.text)
        items = json.loads(text)
        return [FlashcardItem(**item) for item in items]

    # ==========================================
    # OpenAI Integrations
    # ==========================================
    def _generate_plan_openai(
        self, goal: str, syllabus: str, target_days: int, daily_hours: float
    ) -> AIPlanGenerationResponse:
        from openai import OpenAI

        client = OpenAI(api_key=self.api_key)
        prompt = f"""
Goal: {goal}
Target duration: {target_days} days ({daily_hours} hrs/day).
Syllabus:
{syllabus}

Breakdown into structured JSON with subjects, digestible 30-90 min topics (difficulty 1-5, estimated_minutes).
Format:
{{
  "title": "Study Plan Title",
  "summary": "Summary",
  "tips": ["Tip 1", "Tip 2"],
  "subjects": [
    {{
      "name": "Subject Name",
      "color": "#10B981",
      "priority": 2,
      "description": "Description",
      "topics": [
        {{
          "title": "Topic Name",
          "description": "Topic details",
          "estimated_minutes": 60,
          "difficulty": 3
        }}
      ]
    }}
  ]
}}
"""
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are an expert study planning engine. Return valid JSON only."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.4,
        )
        text = self._clean_json_response(response.choices[0].message.content)
        data = json.loads(text)
        return AIPlanGenerationResponse(**data)

    def _generate_quiz_openai(
        self, topic: str, subject: str, description: str, num_questions: int
    ) -> QuizGenerationResponse:
        from openai import OpenAI

        client = OpenAI(api_key=self.api_key)
        prompt = f"Create {num_questions} MCQs for topic '{topic}' ({subject}). Return JSON only with fields: title, topic, questions (list with question, options (4 items), correct_answer, explanation, topic)."
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are a quiz generator. Return valid JSON only."},
                {"role": "user", "content": prompt},
            ],
        )
        text = self._clean_json_response(response.choices[0].message.content)
        data = json.loads(text)
        return QuizGenerationResponse(**data)

    def _generate_flashcards_openai(
        self, topic: str, subject: str, description: str, num_cards: int
    ) -> List[FlashcardItem]:
        from openai import OpenAI

        client = OpenAI(api_key=self.api_key)
        prompt = f"Create {num_cards} flashcards for '{topic}' ({subject}). Return JSON array of objects with front, back, topic, subject."
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are a flashcard generator. Return valid JSON array only."},
                {"role": "user", "content": prompt},
            ],
        )
        text = self._clean_json_response(response.choices[0].message.content)
        items = json.loads(text)
        return [FlashcardItem(**item) for item in items]

    # ==========================================
    # Smart Offline Heuristic Engine
    # ==========================================
    def _generate_plan_offline(
        self, goal: str, syllabus: str, target_days: int, daily_hours: float
    ) -> AIPlanGenerationResponse:
        """Parses lines and keywords to form a cohesive study curriculum."""
        colors = ["#4F46E5", "#059669", "#D97706", "#DC2626", "#8B5CF6", "#06B6D4", "#EC4899"]
        lines = [line.strip() for line in syllabus.splitlines() if line.strip()]

        subjects: List[SubjectInput] = []
        current_subject: Optional[SubjectInput] = None
        color_idx = 0

        # Heuristic keywords for section headers
        header_patterns = [
            r"^(?:chapter|unit|module|section|part|week|subject|topic\s+\d+)\b",
            r"^[A-Z\s0-9]{3,}:$",
            r"^\d+[\.\)]\s+[A-Z]",
            r"^#+\s+",
        ]

        if not lines:
            # Generate sample curriculum based on goal
            title = goal or "Comprehensive Study Plan"
            return AIPlanGenerationResponse(
                title=title,
                summary=f"Automated {target_days}-day curriculum structured for {daily_hours}h daily focus.",
                tips=[
                    "Use active recall after each study block.",
                    "Review spaced repetition cards every morning.",
                    "Take 5-10 minute breaks between 45-minute focus intervals.",
                ],
                subjects=[
                    SubjectInput(
                        name="Core Fundamentals",
                        color="#4F46E5",
                        priority=3,
                        description="Key concepts and foundational knowledge",
                        topics=[
                            TopicInput(title="Fundamental Principles & Terminology", estimated_minutes=60, difficulty=2),
                            TopicInput(title="Core Frameworks & Theories", estimated_minutes=75, difficulty=3),
                            TopicInput(title="Practical Examples & Case Studies", estimated_minutes=60, difficulty=3),
                        ],
                    ),
                    SubjectInput(
                        name="Advanced Applications",
                        color="#059669",
                        priority=3,
                        description="Deeper analysis and complex problem solving",
                        topics=[
                            TopicInput(title="Advanced Problem Sets & Analysis", estimated_minutes=90, difficulty=4),
                            TopicInput(title="Integration & Synthesis", estimated_minutes=75, difficulty=4),
                            TopicInput(title="Comprehensive Review & Exam Simulation", estimated_minutes=90, difficulty=5),
                        ],
                    ),
                ],
            )

        for line in lines:
            is_header = any(re.search(pat, line, re.IGNORECASE) for pat in header_patterns) or line.endswith(":")

            clean_line = re.sub(r"^#+\s*|^\d+[\.\)]\s*|^[-*•]\s*", "", line).strip()
            if not clean_line:
                continue

            if is_header or current_subject is None:
                color = colors[color_idx % len(colors)]
                color_idx += 1
                current_subject = SubjectInput(
                    name=clean_line.rstrip(":"),
                    color=color,
                    priority=2,
                    description=f"Curriculum module for {clean_line}",
                    topics=[],
                )
                subjects.append(current_subject)
            else:
                # Add topic under current subject
                difficulty = 3
                if any(w in clean_line.lower() for w in ["advanced", "complex", "calculus", "proof", "quantum", "expert"]):
                    difficulty = 4
                elif any(w in clean_line.lower() for w in ["intro", "basics", "overview", "definition"]):
                    difficulty = 2

                current_subject.topics.append(
                    TopicInput(
                        title=clean_line,
                        description=f"Study and review key points of {clean_line}",
                        estimated_minutes=60,
                        difficulty=difficulty,
                    )
                )

        # Ensure all subjects have at least one topic
        for subj in subjects:
            if not subj.topics:
                subj.topics.append(
                    TopicInput(
                        title=f"{subj.name} Overview & Key Concepts",
                        description=f"Foundational study for {subj.name}",
                        estimated_minutes=60,
                        difficulty=2,
                    )
                )

        title = f"{goal.strip() or 'Custom Study Plan'}"
        return AIPlanGenerationResponse(
            title=title,
            summary=f"Structured {target_days}-day roadmap with {len(subjects)} modules and {sum(len(s.topics) for s in subjects)} topics.",
            tips=[
                "Stick to daily study quotas to avoid cognitive overload.",
                "Review spaced repetition cards when notified.",
                "Simulate exam conditions with practice quizzes.",
            ],
            subjects=subjects,
        )

    def _generate_quiz_offline(self, topic: str, subject: str, num_questions: int) -> QuizGenerationResponse:
        """Template-based offline active recall questions."""
        templates = [
            (
                f"What is the primary objective or foundational concept of '{topic}' in {subject}?",
                [
                    f"To understand the core mechanisms and rules governing {topic}",
                    f"To bypass theoretical foundations in favor of unverified shortcuts",
                    f"To replace {subject} principles with unrelated methodologies",
                    f"None of the above",
                ],
                f"To understand the core mechanisms and rules governing {topic}",
                f"Mastering {topic} requires a clear grasp of its core principles and application rules.",
            ),
            (
                f"Which approach is most effective when applying {topic} to solve practical problems?",
                [
                    f"Decomposing the problem into first principles relevant to {topic}",
                    f"Memorizing answers without understanding underlying logic",
                    f"Skipping verification and edge-case testing",
                    f"Relying solely on intuition without structured frameworks",
                ],
                f"Decomposing the problem into first principles relevant to {topic}",
                f"First-principles thinking ensures reliable and scalable problem solving in {topic}.",
            ),
            (
                f"What is a common pitfall or misconception when studying {topic}?",
                [
                    f"Confusing correlation with causation or overlooking boundary conditions",
                    f"Practicing too many active recall problems",
                    f"Structuring study sessions into focused intervals",
                    f"Reviewing flashcards consistently",
                ],
                f"Confusing correlation with causation or overlooking boundary conditions",
                f"Boundary conditions and edge cases are frequently misunderstood in {topic}.",
            ),
            (
                f"How does {topic} interconnect with the broader domain of {subject}?",
                [
                    f"It provides essential building blocks that subsequent advanced modules rely on",
                    f"It is completely isolated from all other subjects",
                    f"It contradicts all previously established formulas",
                    f"It is only applicable in historical contexts",
                ],
                f"It provides essential building blocks that subsequent advanced modules rely on",
                f"{topic} acts as a vital pillar supporting higher-level applications across {subject}.",
            ),
            (
                f"When validating mastery of {topic}, which indicator is most reliable?",
                [
                    f"Ability to explain the concept simply (Feynman Technique) and solve novel problems",
                    f"Rereading the textbook chapter multiple times passively",
                    f"Highlighting entire pages in yellow",
                    f"Studying for 8 hours without breaks",
                ],
                f"Ability to explain the concept simply (Feynman Technique) and solve novel problems",
                f"Active explanation and transfer to unseen problems prove true conceptual retention.",
            ),
        ]

        questions: List[QuizQuestionItem] = []
        for i in range(min(num_questions, len(templates))):
            q, opts, ans, exp = templates[i]
            questions.append(
                QuizQuestionItem(
                    question=q,
                    options=opts,
                    correct_answer=ans,
                    explanation=exp,
                    topic=topic,
                )
            )

        return QuizGenerationResponse(
            title=f"{topic} Active Recall Quiz",
            topic=topic,
            questions=questions,
        )

    def _generate_flashcards_offline(self, topic: str, subject: str, num_cards: int) -> List[FlashcardItem]:
        """Generate high-utility offline flashcards."""
        cards = [
            FlashcardItem(
                front=f"What is the definition and core significance of '{topic}'?",
                back=f"'{topic}' defines the fundamental principles in {subject} necessary for structured analysis and problem execution.",
                topic=topic,
                subject=subject,
            ),
            FlashcardItem(
                front=f"What are the 3 key components or steps involved in {topic}?",
                back=f"1. Setup & Identification of parameters\n2. Application of core rules/formulas\n3. Verification and edge-case check.",
                topic=topic,
                subject=subject,
            ),
            FlashcardItem(
                front=f"Explain '{topic}' using the Feynman Technique (as if to a beginner):",
                back=f"Imagine breaking down {topic} into basic cause-and-effect components without jargon to reveal why it works.",
                topic=topic,
                subject=subject,
            ),
            FlashcardItem(
                front=f"What is a critical formula, rule, or theorem central to {topic}?",
                back=f"Review the primary governing relationship and state conditions under which it holds true.",
                topic=topic,
                subject=subject,
            ),
            FlashcardItem(
                front=f"What is the most frequent exam/interview trap regarding {topic}?",
                back=f"Overlooking initial assumptions or misapplying formulas outside their defined constraints.",
                topic=topic,
                subject=subject,
            ),
        ]
        return cards[:num_cards]

    def _clean_json_response(self, text: str) -> str:
        """Strip markdown code fences and whitespace from LLM output."""
        text = text.strip()
        if text.startswith("```"):
            text = re.sub(r"^```(?:json)?\n", "", text)
            text = re.sub(r"\n```$", "", text)
        return text.strip()
