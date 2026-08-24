from datetime import date, timedelta
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from core.models import StudyPlan, Subject, Topic, StudySession, SpacedReview
from core.schemas import PlanCreateRequest


class SchedulePlanner:
    """Intelligent scheduling engine with workload smoothing and spaced repetition seeding."""

    def __init__(self, db: Session):
        self.db = db

    def create_and_schedule_plan(self, plan_data: PlanCreateRequest) -> StudyPlan:
        """Create a new StudyPlan in the database and generate all sessions and initial reviews."""
        # 1. Create StudyPlan
        plan = StudyPlan(
            title=plan_data.title,
            description=plan_data.description,
            start_date=plan_data.start_date,
            target_date=plan_data.target_date,
            daily_hours=plan_data.daily_hours,
            rest_days=",".join(plan_data.rest_days),
            status="active",
        )
        self.db.add(plan)
        self.db.flush()  # Populate plan.id

        # 2. Create Subjects and Topics
        all_topics: List[Topic] = []
        for s_idx, subj_data in enumerate(plan_data.subjects):
            subject = Subject(
                plan_id=plan.id,
                name=subj_data.name,
                color=subj_data.color,
                priority=subj_data.priority,
                description=subj_data.description,
            )
            self.db.add(subject)
            self.db.flush()

            for t_idx, topic_data in enumerate(subj_data.topics):
                topic = Topic(
                    subject_id=subject.id,
                    title=topic_data.title,
                    description=topic_data.description,
                    estimated_minutes=topic_data.estimated_minutes,
                    difficulty=topic_data.difficulty,
                    mastery_score=0.0,
                    status="pending",
                    order_index=t_idx,
                )
                self.db.add(topic)
                self.db.flush()
                all_topics.append(topic)

        # 3. Generate Timetable Schedule
        self._generate_sessions_and_reviews(plan, all_topics)

        self.db.commit()
        self.db.refresh(plan)
        return plan

    def _generate_sessions_and_reviews(self, plan: StudyPlan, topics: List[Topic]):
        """Distribute topics into daily study blocks and seed spaced repetition."""
        rest_days_set = {d.strip().lower() for d in (plan.rest_days or "").split(",") if d.strip()}
        max_daily_minutes = int(plan.daily_hours * 60)

        # Sort topics primarily by subject priority (descending) and difficulty/order
        sorted_topics = sorted(
            topics,
            key=lambda t: (-t.subject.priority, t.difficulty, t.order_index),
        )

        current_date = plan.start_date
        current_day_minutes = 0

        for topic in sorted_topics:
            topic_remaining_mins = topic.estimated_minutes

            while topic_remaining_mins > 0:
                # Skip rest days
                while current_date.strftime("%A").lower() in rest_days_set or current_date > plan.target_date:
                    current_date += timedelta(days=1)
                    current_day_minutes = 0
                    if current_date > plan.target_date + timedelta(days=60):
                        break  # Guard against infinite loops

                available_today = max_daily_minutes - current_day_minutes

                if available_today < 20:
                    # Move to next day
                    current_date += timedelta(days=1)
                    current_day_minutes = 0
                    continue

                session_mins = min(topic_remaining_mins, available_today, 90)

                # Create study session
                session = StudySession(
                    plan_id=plan.id,
                    topic_id=topic.id,
                    scheduled_date=current_date,
                    scheduled_minutes=session_mins,
                    session_type="new_learning",
                )
                self.db.add(session)

                current_day_minutes += session_mins
                topic_remaining_mins -= session_mins

                if current_day_minutes >= max_daily_minutes:
                    current_date += timedelta(days=1)
                    current_day_minutes = 0

            # Seed Spaced Repetition Review (Day 1 review after learning date)
            initial_review_date = current_date + timedelta(days=1)
            # Avoid rest days for review
            while initial_review_date.strftime("%A").lower() in rest_days_set:
                initial_review_date += timedelta(days=1)

            review = SpacedReview(
                plan_id=plan.id,
                topic_id=topic.id,
                scheduled_date=initial_review_date,
                repetition_number=0,
                interval_days=1,
                ease_factor=2.5,
                is_completed=False,
            )
            self.db.add(review)

    def get_schedule_summary(self, plan_id: int) -> Dict[str, Any]:
        """Compute key summary statistics for a given plan."""
        plan = self.db.query(StudyPlan).filter(StudyPlan.id == plan_id).first()
        if not plan:
            return {}

        total_sessions = len(plan.sessions)
        completed_sessions = sum(1 for s in plan.sessions if s.is_completed)
        total_mins_scheduled = sum(s.scheduled_minutes for s in plan.sessions)
        total_mins_completed = sum(s.actual_minutes or s.scheduled_minutes for s in plan.sessions if s.is_completed)

        all_topics = []
        for s in plan.subjects:
            all_topics.extend(s.topics)

        total_topics = len(all_topics)
        mastered_topics = sum(1 for t in all_topics if t.mastery_score >= 80.0)

        return {
            "plan_title": plan.title,
            "start_date": plan.start_date,
            "target_date": plan.target_date,
            "total_sessions": total_sessions,
            "completed_sessions": completed_sessions,
            "progress_percent": round((completed_sessions / total_sessions * 100) if total_sessions else 0, 1),
            "total_hours_scheduled": round(total_mins_scheduled / 60, 1),
            "total_hours_completed": round(total_mins_completed / 60, 1),
            "total_topics": total_topics,
            "mastered_topics": mastered_topics,
        }
