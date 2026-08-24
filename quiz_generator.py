import json
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from core.models import Quiz, QuizQuestion, QuizAttempt, Topic
from engine.ai_client import AIClient
from core.schemas import QuizGenerationResponse, FlashcardItem


class QuizGenerator:
    """Manages AI quiz creation, storage, scoring, and topic mastery updates."""

    def __init__(self, db: Session, ai_client: Optional[AIClient] = None):
        self.db = db
        self.ai_client = ai_client or AIClient()

    def generate_and_save_quiz(
        self,
        plan_id: int,
        topic_id: int,
        num_questions: int = 5,
    ) -> Quiz:
        """Generates questions using AI and saves Quiz & QuizQuestion records in DB."""
        topic = self.db.query(Topic).filter(Topic.id == topic_id).first()
        if not topic:
            raise ValueError(f"Topic {topic_id} not found.")

        quiz_dto: QuizGenerationResponse = self.ai_client.generate_quiz(
            topic_title=topic.title,
            subject_name=topic.subject.name if topic.subject else "General",
            topic_description=topic.description or "",
            num_questions=num_questions,
        )

        quiz = Quiz(
            plan_id=plan_id,
            topic_id=topic.id,
            title=quiz_dto.title or f"{topic.title} Knowledge Quiz",
        )
        self.db.add(quiz)
        self.db.flush()

        for q_item in quiz_dto.questions:
            q_record = QuizQuestion(
                quiz_id=quiz.id,
                question_text=q_item.question,
                options_json=json.dumps(q_item.options),
                correct_answer=q_item.correct_answer,
                explanation=q_item.explanation,
                question_type="mcq",
            )
            self.db.add(q_record)

        self.db.commit()
        self.db.refresh(quiz)
        return quiz

    def record_attempt(
        self,
        quiz_id: int,
        user_answers: Dict[int, str],
    ) -> Dict[str, Any]:
        """
        Evaluate answers, save QuizAttempt, update Topic mastery score.
        user_answers is a dict of {question_id: selected_option_text}.
        """
        quiz = self.db.query(Quiz).filter(Quiz.id == quiz_id).first()
        if not quiz:
            raise ValueError(f"Quiz {quiz_id} not found.")

        questions = quiz.questions
        total = len(questions)
        correct = 0
        details = []

        for q in questions:
            user_ans = user_answers.get(q.id, "").strip()
            is_correct = user_ans.lower() == q.correct_answer.strip().lower()
            if is_correct:
                correct += 1

            details.append({
                "question_id": q.id,
                "question_text": q.question_text,
                "user_answer": user_ans,
                "correct_answer": q.correct_answer,
                "is_correct": is_correct,
                "explanation": q.explanation,
            })

        score_percent = round((correct / total * 100.0) if total > 0 else 0.0, 1)

        attempt = QuizAttempt(
            quiz_id=quiz.id,
            score_percent=score_percent,
            total_questions=total,
            correct_questions=correct,
        )
        self.db.add(attempt)

        # Update topic mastery score (weighted moving average)
        if quiz.topic:
            prev_mastery = quiz.topic.mastery_score or 0.0
            # 60% new score + 40% previous
            new_mastery = round(0.6 * score_percent + 0.4 * prev_mastery, 1)
            quiz.topic.mastery_score = min(100.0, max(0.0, new_mastery))

        self.db.commit()

        return {
            "score_percent": score_percent,
            "correct": correct,
            "total": total,
            "details": details,
            "new_mastery": quiz.topic.mastery_score if quiz.topic else score_percent,
        }

    def get_flashcards_for_topic(
        self,
        topic_id: int,
        num_cards: int = 5,
    ) -> List[FlashcardItem]:
        """Fetch or generate flashcards for a topic."""
        topic = self.db.query(Topic).filter(Topic.id == topic_id).first()
        if not topic:
            return []

        return self.ai_client.generate_flashcards(
            topic_title=topic.title,
            subject_name=topic.subject.name if topic.subject else "General",
            topic_description=topic.description or "",
            num_cards=num_cards,
        )
