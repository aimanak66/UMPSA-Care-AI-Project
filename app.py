import streamlit as st

from src.tab1 import render_tab1
from src.tab2 import render_prediction_tab
from src.tab3 import render_tab3
from src.tab4 import render_tab4

st.set_page_config(
    page_title="UMPSA-Care — AI Student Dropout Risk System",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

PAGES = [
    "📊 Data & Cohort Explorer",
    "🎯 Single-Student Predictor",
    "🏆 AI Model Benchmark",
    "🔍 SHAP XAI & Batch Screener",
]

if "active_page" not in st.session_state:
    st.session_state.active_page = PAGES[0]

st.markdown(
    """
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet">
    <style>
    :root {
        --font: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
    }
    html, body, .stApp, h1, h2, h3, h4, h5, h6, p, label, button, input, select, textarea, li, td, th,
    [data-testid="stMarkdownContainer"],
    [data-testid="stMetricValue"],
    [data-testid="stMetricLabel"],
    [data-testid="stSidebar"] *:not([data-testid="stIconMaterial"]) {
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
    }


    .stApp {
        background-color: #F3F6FA;
    }
    .block-container {
        padding-top: 2.2rem;
        padding-bottom: 2rem;
    }

    /* Hide ONLY right-side Share/GitHub/Menu icons — KEEP sidebar toggle visible */
    [data-testid="stToolbarActions"],
    [data-testid="stMainMenu"],
    [data-testid="stAppDeployButton"] {
        display: none !important;
    }
    header[data-testid="stHeader"] {
        background: transparent !important;
    }

    /* Top Navy Header Bar with Gold Accent Line */
    .portal-topbar {
        background: #103D85;
        border-bottom: 4px solid #FACC15;
        border-radius: 10px;
        padding: 0.72rem 1.4rem;
        margin-bottom: 0.9rem;
        display: flex;
        justify-content: space-between;
        align-items: center;
        color: #FFFFFF;
        box-shadow: 0 4px 12px rgba(16, 61, 133, 0.15);
    }
    .topbar-brand {
        font-size: 1.12rem;
        font-weight: 800;
        letter-spacing: -0.01em;
    }
    .topbar-tag {
        font-size: 0.8rem;
        background: rgba(255, 255, 255, 0.16);
        padding: 0.25rem 0.85rem;
        border-radius: 999px;
        font-weight: 600;
    }

    /* Top Quick-Access Pill Buttons */
    div[data-testid="stHorizontalBlock"] .stButton > button {
        border-radius: 999px !important;
        border: 1px solid #CBD5E1 !important;
        background: #FFFFFF !important;
        color: #0F3D82 !important;
        font-weight: 700 !important;
        font-size: 0.86rem !important;
        padding: 0.45rem 0.9rem !important;
        box-shadow: 0 2px 6px rgba(15, 61, 130, 0.05) !important;
    }
    div[data-testid="stHorizontalBlock"] .stButton > button:hover {
        border-color: #0D9488 !important;
        background: #F0FDFA !important;
    }
    div[data-testid="stHorizontalBlock"] .stButton > button[kind="primary"] {
        background: #E6F7F5 !important;
        border: 2px solid #0D9488 !important;
        color: #0F3D82 !important;
    }

    /* Hero Banner */
    .portal-hero {
        background: linear-gradient(120deg, #0B357A 0%, #1657A8 60%, #0D9488 100%);
        border-radius: 16px;
        padding: 1.35rem 1.8rem;
        margin-top: 0.5rem;
        margin-bottom: 1.2rem;
        color: #FFFFFF;
        box-shadow: 0 8px 20px rgba(16, 61, 133, 0.16);
    }
    .hero-eyebrow {
        color: #FACC15;
        font-size: 0.74rem;
        font-weight: 800;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        margin-bottom: 0.25rem;
    }
    .hero-title {
        font-size: 1.55rem;
        font-weight: 800;
        color: #FFFFFF;
        margin: 0 0 0.65rem 0;
        letter-spacing: -0.02em;
    }
    .hero-pills {
        display: flex;
        flex-wrap: wrap;
        gap: 0.5rem;
    }
    .hero-pill {
        background: rgba(255, 255, 255, 0.16);
        border: 1px solid rgba(255, 255, 255, 0.28);
        color: #FFFFFF;
        padding: 0.24rem 0.78rem;
        border-radius: 999px;
        font-size: 0.76rem;
        font-weight: 600;
    }
    .hero-pill-active {
        background: #FFFFFF;
        color: #0F3D82;
        padding: 0.24rem 0.78rem;
        border-radius: 999px;
        font-size: 0.76rem;
        font-weight: 800;
    }

    /* Sidebar: Mint-Teal Tint + Teal Right Border */
    section[data-testid="stSidebar"] {
        background-color: #E8F5F5;
        border-right: 3px solid #0D9488;
    }
    section[data-testid="stSidebar"] .stButton > button {
        width: 100%;
        text-align: left !important;
        justify-content: flex-start !important;
        background: transparent !important;
        border: none !important;
        border-left: 4px solid transparent !important;
        border-radius: 10px !important;
        color: #0F3D82 !important;
        font-weight: 600 !important;
        padding: 0.6rem 0.85rem !important;
        box-shadow: none !important;
    }
    section[data-testid="stSidebar"] .stButton > button:hover {
        background: rgba(255, 255, 255, 0.65) !important;
    }
    section[data-testid="stSidebar"] .stButton > button[kind="primary"] {
        background: #FFFFFF !important;
        border-left: 4px solid #0D9488 !important;
        color: #0F3D82 !important;
        font-weight: 800 !important;
        box-shadow: 0 3px 10px rgba(15, 61, 130, 0.08) !important;
    }
    .sidebar-card {
        background: #FFFFFF;
        border-left: 4px solid #0D9488;
        border-radius: 12px;
        padding: 0.75rem 0.9rem;
        margin-top: 0.75rem;
        box-shadow: 0 2px 8px rgba(15, 61, 130, 0.06);
        color: #0F3D82;
        font-size: 0.82rem;
        line-height: 1.55;
    }

    /* Main Content White Portal Card */
    div[data-testid="stVerticalBlockBorderWrapper"] {
        background: #FFFFFF;
        border: 1px solid #E2E8F0 !important;
        border-top: 3px solid #0D9488 !important;
        border-radius: 16px !important;
        padding: 1.25rem 1.5rem !important;
        box-shadow: 0 4px 16px rgba(15, 23, 42, 0.05);
    }

    h1, h2, h3 {
        color: #0F3D82 !important;
        font-weight: 800 !important;
        letter-spacing: -0.015em;
    }

    /* Crisp White Rounded KPI Cards */
    div[data-testid="stMetric"] {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-left: 4px solid #0D9488;
        border-radius: 14px;
        padding: 0.95rem 1.15rem;
        box-shadow: 0 3px 10px rgba(15, 23, 42, 0.05);
    }
    div[data-testid="stMetricLabel"] {
        color: #475569;
        font-weight: 600;
        font-size: 0.84rem;
    }
    div[data-testid="stMetricValue"] {
        color: #0F3D82;
        font-weight: 800;
    }

    /* Styled Tables (Ice-Blue Header + Rounded Borders) */
    div[data-testid="stDataFrame"],
    div[data-testid="stTable"] {
        border: 1px solid #CBD5E1;
        border-radius: 12px;
        overflow: hidden;
        box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
    }
    div[data-testid="stTable"] thead tr th {
        background-color: #E6F4F8 !important;
        color: #0F3D82 !important;
        font-weight: 700 !important;
        text-transform: uppercase;
        font-size: 0.78rem !important;
        border-bottom: 1px solid #CBD5E1 !important;
    }
    div[data-testid="stTable"] tbody tr td {
        border-bottom: 1px solid #F1F5F9 !important;
        color: #1E293B !important;
    }

    /* Styled Graph & Image Cards across all 4 tabs */
    div[data-testid="stImage"],
    div[data-testid="stPyplotGlobalUseWarning"],
    div[data-testid="stFullScreenFrame"] > div {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 14px;
        padding: 0.65rem;
        box-shadow: 0 3px 10px rgba(15, 23, 42, 0.04);
    }

    /* Styled Forms & Expanders */
    div[data-testid="stForm"],
    details[data-testid="stExpander"] {
        background: #F8FAFC;
        border: 1px solid #E2E8F0 !important;
        border-radius: 14px !important;
        padding: 0.5rem 0.9rem;
    }

    /* Teal Primary Action Buttons (View/Predict/Download) */
    .stDownloadButton > button[kind="primary"],
    .stFormSubmitButton > button[kind="primary"] {
        background-color: #0D9488 !important;
        color: #FFFFFF !important;
        border: none !important;
        font-weight: 700 !important;
        border-radius: 10px !important;
        padding: 0.5rem 1.2rem !important;
        box-shadow: 0 4px 10px rgba(13, 148, 136, 0.25) !important;
    }
    .stDownloadButton > button[kind="primary"]:hover,
    .stFormSubmitButton > button[kind="primary"]:hover {
        background-color: #0F766E !important;
    }

    /* Footer */
    .portal-footer {
        margin-top: 1.5rem;
        padding-top: 0.85rem;
        border-top: 1px solid #CBD5E1;
        display: flex;
        justify-content: space-between;
        align-items: center;
        color: #0F3D82;
        font-size: 0.85rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# Left Sidebar Navigation
with st.sidebar:
    st.markdown("### 🎓 UMPSA-Care AI")
    st.caption("BSD3513 Introduction to AI • Group H")

    for label in PAGES:
        is_active = st.session_state.active_page == label
        if st.button(
            label,
            key=f"side_{label}",
            use_container_width=True,
            type="primary" if is_active else "secondary",
        ):
            st.session_state.active_page = label
            st.rerun()

    st.markdown(
        """
        <div class="sidebar-card">
            <b>⚡ Dual-Model Architecture</b><br>
            • <b>Model A (Full):</b> Y1 + Y2 GPAs<br>
            • <b>Model B (Early):</b> Y1 GPAs only
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="sidebar-card">
            <b>👥 Group H — UMPSA</b><br>
            • Vasanth Kumar (SD24080)<br>
            • Siti Nur Sabrina (SD24016)<br>
            • Wan Nurul Syamimie (SD24021)<br>
            • Muhamad Aiman (SD24009)
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.caption("Dataset: 500-student synthetic UMPSA benchmark.")

# Top Header Bar
st.markdown(
    """
    <div class="portal-topbar">
        <div class="topbar-brand">🎓 UMPSA-Care &nbsp;|&nbsp; AI Student Dropout Risk Prediction System</div>
        <div class="topbar-tag">BSD3513 • Group H</div>
    </div>
    """,
    unsafe_allow_html=True,
)

# Quick-Access Pill Tabs
pill_cols = st.columns(4)
for col, label in zip(pill_cols, PAGES):
    is_active = st.session_state.active_page == label
    if col.button(
        label,
        key=f"top_{label}",
        use_container_width=True,
        type="primary" if is_active else "secondary",
    ):
        st.session_state.active_page = label
        st.rerun()

# Hero Banner
st.markdown(
    """
    <div class="portal-hero">
        <div class="hero-eyebrow">PENASIHAT AKADEMIK DECISION SUPPORT PORTAL</div>
        <div class="hero-title">UMPSA-Care: Student Academic Performance & Dropout Risk System</div>
        <div class="hero-pills">
            <span class="hero-pill-active">● ACTIVE v1.0</span>
            <span class="hero-pill">🏛️ Pusat Sains Matematik, UMPSA</span>
            <span class="hero-pill">🧠 RF • XGBoost • MLP</span>
            <span class="hero-pill">🔍 SHAP Explainable AI</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# Unified White Portal Card for Every Tab
with st.container(border=True):
    if st.session_state.active_page == PAGES[0]:
        render_tab1()
    elif st.session_state.active_page == PAGES[1]:
        render_prediction_tab()
    elif st.session_state.active_page == PAGES[2]:
        render_tab3()
    else:
        render_tab4()

# Footer
st.markdown(
    """
    <div class="portal-footer">
        <div><span style="color:#0D9488; font-weight:900;">●</span> &nbsp;<b>UMPSA-Care AI</b> • Pusat Sains Matematik, UMPSA</div>
        <div style="color:#64748B;">BSD3513 Group H • Release 1.0</div>
    </div>
    """,
    unsafe_allow_html=True,
)