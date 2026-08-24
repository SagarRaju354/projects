import streamlit as st


def render_header(title: str = "CogniPlan AI", subtitle: str = "Intelligent Adaptive Study Planner"):
    st.markdown(
        f"""
        <div class="app-header">
            <h1>✨ {title}</h1>
            <p>{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_stat_card(label: str, value: str, sub: str = "", col=None):
    html = f"""
    <div class="stat-card">
        <div class="stat-label">{label}</div>
        <div class="stat-value">{value}</div>
        {f'<div class="stat-sub">{sub}</div>' if sub else ''}
    </div>
    """
    if col:
        col.markdown(html, unsafe_allow_html=True)
    else:
        st.markdown(html, unsafe_allow_html=True)


def render_task_card(
    title: str,
    subject: str,
    minutes: int,
    is_completed: bool,
    session_type: str = "new_learning",
    difficulty: int = 3,
):
    type_emoji = {
        "new_learning": "📖 Study",
        "review": "🔄 Review",
        "quiz": "📝 Quiz",
        "practice": "⚡ Practice",
    }.get(session_type, "📚 Task")

    diff_stars = "★" * difficulty + "☆" * (5 - difficulty)
    status_class = "completed" if is_completed else ""

    html = f"""
    <div class="task-card {status_class}">
        <div style="display: flex; justify-content: space-between; align-items: center;">
            <div class="task-title">{"✅ " if is_completed else ""}{title}</div>
            <span style="font-size: 0.8rem; color: #818cf8; font-weight: 600;">{type_emoji}</span>
        </div>
        <div class="task-meta">
            <span><strong>Subject:</strong> {subject}</span> • 
            <span>⏱️ {minutes} mins</span> • 
            <span>Difficulty: {diff_stars}</span>
        </div>
    </div>
    """
    st.markdown(html, unsafe_allow_html=True)
