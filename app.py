import streamlit as st

from src.tab1 import render_tab1
from src.tab2 import render_prediction_tab
from src.tab3 import render_tab3
from src.tab4 import render_tab4

st.set_page_config(
    page_title="UMPSA-Care | MyGading AI Portal",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Official UMPSA MyGading Portal CSS
st.markdown(
    """
    <style>
        /* Hide Streamlit top-right toolbar (Share, GitHub, menu) */
    [data-testid="stToolbar"] {
        display: none !important;
    }
    header[data-testid="stHeader"] {
        background: transparent !important;
    }

    /* Clean page background & spacing */
    .stApp {
        background-color: #F8FAFC;
    }
    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 2rem;
    }

    /* Top MyGading Navy Bar with Gold Accent Line */
    .mygading-topbar {
        background: #103D85;
        border-bottom: 4px solid #FACC15;
        border-radius: 10px;
        padding: 0.75rem 1.4rem;
        margin-bottom: 1.1rem;
        display: flex;
        justify-content: space-between;
        align-items: center;
        color: #FFFFFF;
        box-shadow: 0 4px 12px rgba(16, 61, 133, 0.15);
    }
    .topbar-brand {
        font-size: 1.2rem;
        font-weight: 800;
        letter-spacing: 0.01em;
    }
    .topbar-user {
        font-size: 0.85rem;
        background: rgba(255, 255, 255, 0.15);
        padding: 0.3rem 0.85rem;
        border-radius: 999px;
        font-weight: 600;
    }

    /* MyGading Hero Welcome Banner */
    .mygading-hero {
        background: linear-gradient(120deg, #0B357A 0%, #1657A8 60%, #0D9488 100%);
        border-radius: 16px;
        padding: 1.5rem 1.8rem;
        margin-bottom: 1.25rem;
        color: #FFFFFF;
        position: relative;
        overflow: hidden;
        box-shadow: 0 8px 20px rgba(16, 61, 133, 0.18);
    }
    .hero-eyebrow {
        color: #FACC15;
        font-size: 0.78rem;
        font-weight: 800;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        margin-bottom: 0.25rem;
    }
    .hero-title {
        font-size: 1.75rem;
        font-weight: 800;
        color: #FFFFFF;
        margin: 0 0 0.65rem 0;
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
        padding: 0.25rem 0.8rem;
        border-radius: 999px;
        font-size: 0.78rem;
        font-weight: 600;
    }
    .hero-pill-active {
        background: #FFFFFF;
        color: #0F3D82;
        padding: 0.25rem 0.8rem;
        border-radius: 999px;
        font-size: 0.78rem;
        font-weight: 800;
    }

    /* Sidebar: Mint-Teal Tint + Teal Right Border (MyGading style) */
    section[data-testid="stSidebar"] {
        background-color: #E8F5F5;
        border-right: 3px solid #0D9488;
    }
    .sidebar-pill {
        background: #FFFFFF;
        border-left: 4px solid #0D9488;
        border-radius: 10px;
        padding: 0.75rem 0.9rem;
        margin-bottom: 0.8rem;
        box-shadow: 0 2px 8px rgba(15, 61, 130, 0.07);
        color: #0F3D82;
        font-size: 0.86rem;
        line-height: 1.55;
    }

    /* Headings in UMPSA Navy */
    h1, h2, h3 {
        color: #0F3D82 !important;
    }

    /* Crisp White Rounded KPI Cards */
    div[data-testid="stMetric"] {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-left: 4px solid #0D9488;
        border-radius: 12px;
        padding: 0.9rem 1.1rem;
        box-shadow: 0 3px 10px rgba(15, 23, 42, 0.05);
    }
    div[data-testid="stMetricLabel"] {
        color: #475569;
        font-weight: 600;
    }
    div[data-testid="stMetricValue"] {
        color: #0F3D82;
        font-weight: 800;
    }

    /* MyGading Underline Tabs (Teal Active Bar) */
    .stTabs [data-baseweb="tab-list"] {
        gap: 0.4rem;
        background-color: #FFFFFF;
        padding: 0.35rem 0.5rem 0 0.5rem;
        border-radius: 10px 10px 0 0;
        border-bottom: 2px solid #E2E8F0;
    }
    .stTabs [data-baseweb="tab"] {
        font-weight: 700;
        color: #475569;
        padding: 0.65rem 1.1rem;
    }
    .stTabs [aria-selected="true"] {
        color: #0F3D82 !important;
        border-bottom: 3px solid #0D9488 !important;
    }
    .stTabs [data-baseweb="tab-highlight"] {
        background-color: #0D9488 !important;
    }

    /* Primary Buttons in MyGading Gold/Yellow */
    .stButton > button[kind="primary"],
    .stDownloadButton > button[kind="primary"],
    .stFormSubmitButton > button[kind="primary"] {
        background-color: #FACC15 !important;
        color: #0F172A !important;
        border: none !important;
        font-weight: 700 !important;
        border-radius: 8px !important;
    }
    .stButton > button[kind="primary"]:hover,
    .stDownloadButton > button[kind="primary"]:hover,
    .stFormSubmitButton > button[kind="primary"]:hover {
        background-color: #EAB308 !important;
        color: #0F172A !important;
    }

    /* MyGading Footer */
    .mygading-footer {
        margin-top: 2rem;
        padding-top: 0.85rem;
        border-top: 1px solid #CBD5E1;
        display: flex;
        justify-content: space-between;
        align-items: center;
        color: #0F3D82;
        font-size: 0.88rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# Sidebar (MyGading Navigation & Info)
with st.sidebar:
    st.markdown("### 🎓 UMPSA MyGading")
    st.caption("UMPSA-Care AI Decision Support • BSD3513")

    st.markdown(
        """
        <div class="sidebar-pill">
            <b>⚡ Dual-Model AI Engine</b><br>
            • <b>Model A (Full):</b> Y1 + Y2 GPAs + Profile<br>
            • <b>Model B (Early Warning):</b> Y1 GPAs only
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="sidebar-pill">
            <b>👥 Group H — Pusat Sains Matematik</b><br>
            • Vasanth Kumar (SD24080) — Tab 1<br>
            • Siti Nur Sabrina (SD24016) — Tab 2<br>
            • Wan Nurul Syamimie (SD24021) — Tab 3<br>
            • Muhamad Aiman (SD24009) — Tab 4 & App
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.info("Dataset: 500-student synthetic UMPSA Data Science benchmark.")

# Top MyGading Header Bar
st.markdown(
    """
    <div class="mygading-topbar">
        <div class="topbar-brand">🎓 UMPSA MyGading &nbsp;|&nbsp; UMPSA-Care AI Portal</div>
        <div class="topbar-user">Group H • BSD3513 AI</div>
    </div>
    """,
    unsafe_allow_html=True,
)

# Hero Banner (MyGading Dashboard Style)
st.markdown(
    """
    <div class="mygading-hero">
        <div class="hero-eyebrow">SELAMAT DATANG / PENASIHAT AKADEMIK AI PORTAL</div>
        <div class="hero-title">UMPSA-Care: Student Academic Performance & Dropout Risk System</div>
        <div class="hero-pills">
            <span class="hero-pill-active">● ACTIVE v1.0</span>
            <span class="hero-pill">🏛️ Centre for Mathematical Sciences</span>
            <span class="hero-pill">🧠 RF • XGBoost • MLP</span>
            <span class="hero-pill">🔍 SHAP Explainable AI</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# 4-Tab Navigation
tab1, tab2, tab3, tab4 = st.tabs([
    "📊 1. Data & Cohort Explorer",
    "🎯 2. Single-Student Predictor",
    "🏆 3. AI Model Benchmark",
    "🔍 4. SHAP XAI & Batch Screener",
])

with tab1:
    render_tab1()

with tab2:
    render_prediction_tab()

with tab3:
    render_tab3()

with tab4:
    render_tab4()

# Official MyGading-style Footer
st.markdown(
    """
    <div class="mygading-footer">
        <div><span style="color:#0D9488; font-weight:900;">●</span> &nbsp;<i><b>Aspire • Dynamic • Agile • Balanced</b></i></div>
        <div style="color:#64748B;">UMPSA-Care AI • Release 1.0</div>
    </div>
    """,
    unsafe_allow_html=True,
)