import streamlit as st
from core.database import init_db, get_db_session
from ui.styles import CUSTOM_CSS
from ui.components import render_header
from ui.views import (
    render_dashboard_view,
    render_generator_view,
    render_flashcards_view,
    render_quiz_view,
    render_analytics_view,
    render_settings_view,
)

# Set Streamlit Page Config
st.set_page_config(
    page_title="CogniPlan AI - Smart Study Planner",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Apply CSS
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

# Initialize Database
init_db()
db = get_db_session()


def main():
    # Sidebar Navigation
    with st.sidebar:
        st.markdown(
            """
            <div style="text-align: center; padding: 12px 0;">
                <h2 style="margin: 0; color: #818cf8; font-weight: 800;">🧠 CogniPlan AI</h2>
                <p style="font-size: 0.85rem; color: #94a3b8; margin-top: 4px;">Smart Adaptive Study Suite</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown("---")

        page = st.radio(
            "Navigation",
            [
                "📅 Daily Dashboard & Timer",
                "🎯 AI Plan Generator",
                "🧠 Spaced Repetition",
                "📝 AI Quiz Arena",
                "📊 Analytics & Mastery",
                "⚙️ Settings & Calendar Export",
            ],
            index=0,
            label_visibility="collapsed",
        )

        st.markdown("---")
        st.caption("🚀 **CogniPlan AI v1.0**")
        st.caption("Powered by Gemini, OpenAI & SM-2 Spaced Repetition")

    # Render Header Banner
    render_header("CogniPlan AI", "Your Adaptive AI Study Planner, Memory Coach & Timetable Engine")

    # Route Views
    if page == "📅 Daily Dashboard & Timer":
        render_dashboard_view(db)
    elif page == "🎯 AI Plan Generator":
        render_generator_view(db)
    elif page == "🧠 Spaced Repetition":
        render_flashcards_view(db)
    elif page == "📝 AI Quiz Arena":
        render_quiz_view(db)
    elif page == "📊 Analytics & Mastery":
        render_analytics_view(db)
    elif page == "⚙️ Settings & Calendar Export":
        render_settings_view(db)


if __name__ == "__main__":
    try:
        main()
    finally:
        db.close()
