from datetime import date, timedelta
from typing import Dict, Any, List
from sqlalchemy.orm import Session
from core.models import StudyPlan, StudySession, SpacedReview


class ScheduleRebalancer:
    """Adaptive rescheduling engine for missed sessions and workload rebalancing."""

    def __init__(self, db: Session):
        self.db = db

    def rebalance_plan(self, plan_id: int, from_date: date = None) -> Dict[str, Any]:
        """
        Takes all uncompleted sessions prior to `from_date` (or today) and
        redistributes them forward across remaining available study days.
        """
        if from_date is None:
            from_date = date.today()

        plan = self.db.query(StudyPlan).filter(StudyPlan.id == plan_id).first()
        if not plan:
            raise ValueError(f"Plan ID {plan_id} not found.")

        rest_days_set = {d.strip().lower() for d in (plan.rest_days or "").split(",") if d.strip()}
        max_daily_minutes = int(plan.daily_hours * 60)

        # 1. Fetch overdue uncompleted sessions
        overdue_sessions: List[StudySession] = (
            self.db.query(StudySession)
            .filter(
                StudySession.plan_id == plan_id,
                StudySession.is_completed == False,
                StudySession.scheduled_date < from_date,
            )
            .all()
        )

        # 2. Fetch future uncompleted sessions
        future_sessions: List[StudySession] = (
            self.db.query(StudySession)
            .filter(
                StudySession.plan_id == plan_id,
                StudySession.is_completed == False,
                StudySession.scheduled_date >= from_date,
            )
            .order_by(StudySession.scheduled_date.asc())
            .all()
        )

        all_pending_sessions = overdue_sessions + future_sessions
        if not all_pending_sessions:
            return {
                "rescheduled_count": 0,
                "message": "No pending sessions to rebalance! You are completely up to date.",
            }

        # 3. Redistribute forward starting from `from_date`
        curr_date = from_date
        daily_allocations: Dict[date, int] = {}

        for session in all_pending_sessions:
            # Advance to valid study day
            while (
                curr_date.strftime("%A").lower() in rest_days_set
                or daily_allocations.get(curr_date, 0) + session.scheduled_minutes > max_daily_minutes
            ):
                if daily_allocations.get(curr_date, 0) + session.scheduled_minutes > max_daily_minutes:
                    curr_date += timedelta(days=1)
                elif curr_date.strftime("%A").lower() in rest_days_set:
                    curr_date += timedelta(days=1)

            session.scheduled_date = curr_date
            daily_allocations[curr_date] = daily_allocations.get(curr_date, 0) + session.scheduled_minutes

        # 4. Also adjust overdue spaced reviews to today
        overdue_reviews = (
            self.db.query(SpacedReview)
            .filter(
                SpacedReview.plan_id == plan_id,
                SpacedReview.is_completed == False,
                SpacedReview.scheduled_date < from_date,
            )
            .all()
        )
        for rev in overdue_reviews:
            rev.scheduled_date = from_date

        self.db.commit()

        return {
            "rescheduled_count": len(overdue_sessions),
            "total_pending_reorganized": len(all_pending_sessions),
            "new_completion_estimate": curr_date,
            "message": f"Successfully rebalanced {len(overdue_sessions)} overdue sessions across remaining days!",
        }
