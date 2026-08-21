"""Rich Terminal CLI for CogniPlan AI Study Planner."""
import sys
from datetime import date
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.prompt import Prompt, Confirm, IntPrompt
from core.database import init_db, get_db_session
from core.models import StudyPlan, StudySession, SpacedReview, StudyLog
from engine.planner import SchedulePlanner
from engine.rebalancer import ScheduleRebalancer
from engine.spaced_repetition import calculate_next_review, SM2Rating
from core.schemas import PlanCreateRequest, SubjectInput, TopicInput

console = Console()


def show_banner():
    console.print(
        Panel.fit(
            "[bold cyan]🧠 CogniPlan AI - Smart Study Planner CLI[/bold cyan]\n"
            "[dim]Adaptive Scheduling • Spaced Repetition (SM-2) • Focus Tracking[/dim]",
            border_style="bright_blue",
        )
    )


def list_plans(db):
    plans = db.query(StudyPlan).all()
    if not plans:
        console.print("[yellow]No study plans found. Create one with option 2.[/yellow]")
        return None

    table = Table(title="📚 Study Plans", border_style="blue")
    table.add_column("ID", justify="center", style="cyan")
    table.add_column("Title", style="bold white")
    table.add_column("Target Date", justify="center", style="green")
    table.add_column("Daily Hrs", justify="center", style="yellow")
    table.add_column("Status", justify="center", style="magenta")

    for p in plans:
        table.add_row(str(p.id), p.title, str(p.target_date), f"{p.daily_hours}h", p.status)

    console.print(table)
    return plans


def show_today_agenda(db):
    today = date.today()
    sessions = db.query(StudySession).filter(StudySession.scheduled_date == today).all()

    if not sessions:
        console.print(f"[green]🎉 No study sessions scheduled for today ({today}).[/green]")
        return

    table = Table(title=f"📅 Today's Agenda ({today})", border_style="cyan")
    table.add_column("ID", justify="center", style="cyan")
    table.add_column("Subject", style="yellow")
    table.add_column("Topic", style="bold white")
    table.add_column("Mins", justify="center", style="blue")
    table.add_column("Status", justify="center")

    for s in sessions:
        topic_name = s.topic.title if s.topic else "General"
        subj_name = s.topic.subject.name if (s.topic and s.topic.subject) else "Subject"
        status = "[green]✓ Done[/green]" if s.is_completed else "[red]Pending[/red]"
        table.add_row(str(s.id), subj_name, topic_name, f"{s.scheduled_minutes}m", status)

    console.print(table)


def log_session_done(db):
    show_today_agenda(db)
    s_id = IntPrompt.ask("[bold cyan]Enter Session ID to mark completed[/bold cyan]")
    session = db.query(StudySession).filter(StudySession.id == s_id).first()
    if session:
        session.is_completed = True
        session.actual_minutes = session.scheduled_minutes
        db.add(StudyLog(date=date.today(), duration_minutes=session.scheduled_minutes, notes="Logged via CLI"))
        db.commit()
        console.print(f"[bold green]✓ Session #{s_id} marked as complete![/bold green]")
    else:
        console.print("[red]Session not found![/red]")


def main_cli():
    init_db()
    db = get_db_session()
    show_banner()

    while True:
        console.print("\n[bold yellow]Main Menu:[/bold yellow]")
        console.print("1. 📅 View Today's Study Agenda")
        console.print("2. 📚 List All Study Plans")
        console.print("3. ✓ Mark Session Completed")
        console.print("4. ⚡ Adaptive Rebalance Schedule")
        console.print("5. 🚪 Exit")

        choice = Prompt.ask("Select an option", choices=["1", "2", "3", "4", "5"], default="1")

        if choice == "1":
            show_today_agenda(db)
        elif choice == "2":
            list_plans(db)
        elif choice == "3":
            log_session_done(db)
        elif choice == "4":
            plans = list_plans(db)
            if plans:
                pid = IntPrompt.ask("Enter Plan ID to rebalance")
                reb = ScheduleRebalancer(db)
                res = reb.rebalance_plan(pid)
                console.print(f"[bold green]{res['message']}[/bold green]")
        elif choice == "5":
            console.print("[cyan]Goodbye and happy studying! 🚀[/cyan]")
            break


if __name__ == "__main__":
    main_cli()
