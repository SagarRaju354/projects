"""Custom CSS styles and themes for CogniPlan AI Study Planner."""

CUSTOM_CSS = """
<style>
/* Main Container Styling */
.main {
    background-color: #0f172a;
    color: #f8fafc;
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
}

/* Header Banner */
.app-header {
    background: linear-gradient(135deg, #4f46e5 0%, #7c3aed 50%, #db2777 100%);
    padding: 24px;
    border-radius: 16px;
    color: white;
    margin-bottom: 24px;
    box-shadow: 0 10px 25px -5px rgba(79, 70, 229, 0.3);
}

.app-header h1 {
    font-size: 2.2rem;
    font-weight: 800;
    margin: 0;
    letter-spacing: -0.5px;
}

.app-header p {
    font-size: 1.05rem;
    opacity: 0.92;
    margin: 6px 0 0 0;
}

/* Metric / Stat Card */
.stat-card {
    background: #1e293b;
    border: 1px solid #334155;
    border-radius: 12px;
    padding: 18px 20px;
    box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.2);
    transition: transform 0.2s ease, border-color 0.2s ease;
}

.stat-card:hover {
    transform: translateY(-2px);
    border-color: #6366f1;
}

.stat-label {
    font-size: 0.85rem;
    color: #94a3b8;
    text-transform: uppercase;
    letter-spacing: 0.8px;
    font-weight: 600;
}

.stat-value {
    font-size: 1.8rem;
    font-weight: 700;
    color: #f8fafc;
    margin-top: 4px;
}

.stat-sub {
    font-size: 0.8rem;
    color: #10b981;
    margin-top: 2px;
}

/* Study Task Item Card */
.task-card {
    background: #1e293b;
    border-left: 4px solid #6366f1;
    border-radius: 8px;
    padding: 14px 18px;
    margin-bottom: 12px;
    border-top: 1px solid #334155;
    border-right: 1px solid #334155;
    border-bottom: 1px solid #334155;
}

.task-card.completed {
    border-left-color: #10b981;
    opacity: 0.75;
}

.task-title {
    font-size: 1.05rem;
    font-weight: 600;
    color: #f8fafc;
}

.task-meta {
    font-size: 0.82rem;
    color: #94a3b8;
    margin-top: 4px;
}

/* Flashcard Container */
.flashcard-box {
    background: linear-gradient(145deg, #1e293b, #0f172a);
    border: 2px solid #4f46e5;
    border-radius: 16px;
    padding: 36px 28px;
    text-align: center;
    min-height: 220px;
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    box-shadow: 0 12px 30px rgba(0,0,0,0.35);
    margin: 16px 0;
}

.flashcard-front {
    font-size: 1.3rem;
    font-weight: 600;
    color: #e0e7ff;
}

.flashcard-back {
    font-size: 1.15rem;
    color: #34d399;
    margin-top: 16px;
    border-top: 1px dashed #475569;
    padding-top: 16px;
}

/* Timer Display */
.timer-display {
    font-family: 'Courier New', monospace;
    font-size: 3.5rem;
    font-weight: 800;
    color: #38bdf8;
    text-align: center;
    letter-spacing: 2px;
    background: #0f172a;
    border: 2px solid #0284c7;
    border-radius: 16px;
    padding: 16px;
    margin: 16px 0;
}

/* Pill Badges */
.badge-pill {
    display: inline-block;
    padding: 3px 10px;
    border-radius: 9999px;
    font-size: 0.75rem;
    font-weight: 600;
}
</style>
"""
