import datetime
from typing import Optional
from icalendar import Calendar, Event
from sqlalchemy.orm import Session
from core.models import StudyPlan, StudySession


def export_to_ics(plan: StudyPlan) -> bytes:
    """
    Generate standard iCalendar (.ics) bytes from a StudyPlan's scheduled sessions.
    Compatible with Google Calendar, Apple Calendar, and Outlook.
    """
    cal = Calendar()
    cal.add("prodid", "-//CogniPlan AI Study Planner//EN")
    cal.add("version", "2.0")
    cal.add("x-wr-calname", f"Study Plan: {plan.title}")

    for session in plan.sessions:
        event = Event()
        topic_title = session.topic.title if session.topic else "Study Block"
        subject_name = session.topic.subject.name if (session.topic and session.topic.subject) else "Study"

        summary = f"[{subject_name}] {topic_title}"
        if session.session_type == "review":
            summary = f"🔄 Review: {topic_title}"
        elif session.session_type == "quiz":
            summary = f"📝 Quiz: {topic_title}"

        event.add("summary", summary)

        description = (
            f"Subject: {subject_name}\n"
            f"Topic: {topic_title}\n"
            f"Estimated Minutes: {session.scheduled_minutes} min\n"
            f"Difficulty: {session.topic.difficulty if session.topic else 3}/5\n"
            f"Status: {'Completed' if session.is_completed else 'Scheduled'}\n"
        )
        if session.topic and session.topic.description:
            description += f"\nDescription:\n{session.topic.description}"

        event.add("description", description)

        # Scheduled date start at 09:00 AM local time
        start_datetime = datetime.datetime.combine(session.scheduled_date, datetime.time(9, 0))
        end_datetime = start_datetime + datetime.timedelta(minutes=session.scheduled_minutes)

        event.add("dtstart", start_datetime)
        event.add("dtend", end_datetime)
        event.add("dtstamp", datetime.datetime.now())
        event.add("uid", f"session-{session.id}@{plan.id}.cogniplan.ai")

        cal.add_component(event)

    return cal.to_ical()


def export_to_markdown(plan: StudyPlan) -> str:
    """Generate a clean markdown study roadmap document."""
    lines = [
        f"# 📚 Study Plan: {plan.title}",
        f"**Target Date:** {plan.target_date} | **Daily Hours:** {plan.daily_hours}h | **Status:** {plan.status.upper()}",
        "",
        "## 📖 Subjects & Modules",
    ]

    for subj in plan.subjects:
        lines.append(f"### {subj.name} (Priority: {subj.priority}/3)")
        if subj.description:
            lines.append(f"*{subj.description}*\n")
        for topic in subj.topics:
            lines.append(
                f"- [ ] **{topic.title}** ({topic.estimated_minutes} min, Difficulty: {topic.difficulty}/5) - Mastery: {topic.mastery_score:.0f}%"
            )
        lines.append("")

    lines.append("## 📅 Schedule Overview")
    sessions_by_date = {}
    for s in sorted(plan.sessions, key=lambda x: x.scheduled_date):
        sessions_by_date.setdefault(s.scheduled_date, []).append(s)

    for dt, s_list in sessions_by_date.items():
        lines.append(f"### {dt.strftime('%A, %b %d, %Y')}")
        for s in s_list:
            status_box = "[x]" if s.is_completed else "[ ]"
            t_name = s.topic.title if s.topic else "Study Block"
            s_name = s.topic.subject.name if (s.topic and s.topic.subject) else "General"
            lines.append(f"- {status_box} **{s_name}**: {t_name} ({s.scheduled_minutes} min)")
        lines.append("")

    return "\n".join(lines)
