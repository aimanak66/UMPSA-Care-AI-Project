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

MENU = {
    "Data & Cohort Explorer": [
        "Student Data Explorer",
        "EDA Charts (All Students)",
        "Data Dictionary",
    ],
    "Single-Student Predictor": [
        "Risk Prediction Form",
        "Model CV & Holdout Summary",
    ],
    "AI Model Benchmark": [
        "Performance Metrics Table",
        "Confusion Matrix",
        "ROC Curves",
    ],
    "SHAP XAI & Batch Screener": [
        "Global SHAP Importance",
        "Batch Cohort CSV Screener",
        "Individual SHAP Drill-Down",
    ],
}

if "active_page" not in st.session_state:
    st.session_state.active_page = "Data & Cohort Explorer"
if "active_section" not in st.session_state:
    st.session_state.active_section = MENU[st.session_state.active_page][0]
if "expanded_page" not in st.session_state:
    st.session_state.expanded_page = "Data & Cohort Explorer"

st.markdown(
    '<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet">',
    unsafe_allow_html=True,
)

st.markdown(
    """<style>
:root {
    --font: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
}
html, body, .stApp, h1, h2, h3, h4, h5, h6, p, label, button, input, select, textarea, li, td, th,
[data-testid="stMarkdownContainer"],
[data-testid="stMetricValue"],
[data-testid="stMetricLabel"] {
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
}
.stApp { background-color: #F3F6FA; }
.block-container { padding-top: 2rem; padding-bottom: 2rem; }
[data-testid="stToolbarActions"],
[data-testid="stMainMenu"],
[data-testid="stAppDeployButton"] { display: none !important; }
header[data-testid="stHeader"] { background: transparent !important; }

/* Upgrade ugly green monospace `code` tags into sleek portal pill badges */
code {
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    background-color: #E6F4F8 !important;
    color: #0F3D82 !important;
    font-weight: 700 !important;
    font-size: 0.85em !important;
    padding: 0.14rem 0.48rem !important;
    border-radius: 6px !important;
    border: 1px solid #CBE6F0 !important;
}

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
.topbar-brand { font-size: 1.12rem; font-weight: 800; letter-spacing: -0.01em; }
.topbar-tag {
    font-size: 0.8rem;
    background: rgba(255, 255, 255, 0.16);
    padding: 0.25rem 0.85rem;
    border-radius: 999px;
    font-weight: 600;
}

.portal-hero {
    background: linear-gradient(120deg, #0B357A 0%, #1657A8 60%, #0D9488 100%);
    border-radius: 16px;
    padding: 1.25rem 1.7rem;
    margin-bottom: 1.1rem;
    color: #FFFFFF;
    box-shadow: 0 8px 20px rgba(16, 61, 133, 0.16);
}
.hero-eyebrow {
    color: #FACC15;
    font-size: 0.74rem;
    font-weight: 800;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    margin-bottom: 0.2rem;
}
.hero-title {
    font-size: 1.5rem;
    font-weight: 800;
    color: #FFFFFF;
    margin: 0 0 0.55rem 0;
    letter-spacing: -0.02em;
}
.hero-pills { display: flex; flex-wrap: wrap; gap: 0.45rem; }
.hero-pill {
    background: rgba(255, 255, 255, 0.16);
    border: 1px solid rgba(255, 255, 255, 0.28);
    color: #FFFFFF;
    padding: 0.22rem 0.75rem;
    border-radius: 999px;
    font-size: 0.75rem;
    font-weight: 600;
}
.hero-pill-active {
    background: #FFFFFF;
    color: #0F3D82;
    padding: 0.22rem 0.75rem;
    border-radius: 999px;
    font-size: 0.75rem;
    font-weight: 800;
}

/* Sidebar: Mint-Teal Tint + Left-Aligned Full-Text Navigation */
section[data-testid="stSidebar"] {
    background-color: #E8F5F5;
    border-right: 3px solid #0D9488;
}
section[data-testid="stSidebar"] .stButton > button {
    width: 100%;
    display: flex !important;
    justify-content: flex-start !important;
    align-items: center !important;
    text-align: left !important;
    background: transparent !important;
    border: none !important;
    border-left: 4px solid transparent !important;
    border-radius: 10px !important;
    color: #0F3D82 !important;
    font-weight: 600 !important;
    font-size: 0.88rem !important;
    padding: 0.46rem 0.75rem !important;
    box-shadow: none !important;
    white-space: normal !important;
    height: auto !important;
}
section[data-testid="stSidebar"] .stButton > button > div {
    display: flex !important;
    justify-content: flex-start !important;
    width: 100% !important;
}
section[data-testid="stSidebar"] .stButton > button [data-testid="stMarkdownContainer"] {
    flex: 1 !important;
    width: 100% !important;
}
section[data-testid="stSidebar"] .stButton > button p {
    display: flex !important;
    justify-content: space-between !important;
    align-items: center !important;
    width: 100% !important;
    text-align: left !important;
    margin: 0 !important;
}

section[data-testid="stSidebar"] .stButton > button {
    position: relative !important;
    padding-right: 2rem !important;
}
section[data-testid="stSidebar"] .stButton > button p span {
    position: absolute !important;
    right: 0.75rem !important;
    top: 50% !important;
    transform: translateY(-50%) !important;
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
    padding: 0.7rem 0.85rem;
    margin-top: 0.75rem;
    box-shadow: 0 2px 8px rgba(15, 61, 130, 0.06);
    color: #0F3D82;
    font-size: 0.8rem;
    line-height: 1.5;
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
h1, h2, h3 { color: #0F3D82 !important; font-weight: 800 !important; }
div[data-testid="stMetric"] {
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-left: 4px solid #0D9488;
    border-radius: 14px;
    padding: 0.9rem 1.1rem;
    box-shadow: 0 3px 10px rgba(15, 23, 42, 0.05);
}
div[data-testid="stMetricLabel"] { color: #475569; font-weight: 600; font-size: 0.84rem; }
div[data-testid="stMetricValue"] { color: #0F3D82; font-weight: 800; }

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
}
div[data-testid="stImage"],
div[data-testid="stFullScreenFrame"] > div {
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 14px;
    padding: 0.6rem;
    box-shadow: 0 3px 10px rgba(15, 23, 42, 0.04);
}
.stDownloadButton > button[kind="primary"],
.stFormSubmitButton > button[kind="primary"] {
    background-color: #0D9488 !important;
    color: #FFFFFF !important;
    border: none !important;
    font-weight: 700 !important;
    border-radius: 10px !important;
}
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
</style>""",
    unsafe_allow_html=True,
)

# Left Sidebar with Toggleable Expand/Collapse + Outline Material Icons
with st.sidebar:
    st.markdown("### 🎓 UMPSA-Care AI")
    st.caption("BSD3513 Introduction to AI • Group H")

    for page_name, sections in MENU.items():
        is_page_active = st.session_state.active_page == page_name
        is_expanded = st.session_state.expanded_page == page_name
        arrow = " :material/keyboard_arrow_down:" if is_expanded else " :material/chevron_right:"

        if st.button(
            f"{page_name}{arrow}",
            key=f"nav_{page_name}",
            icon=":material/folder:",
            use_container_width=True,
            type="primary" if is_page_active else "secondary",
        ):
            if is_expanded:
                st.session_state.expanded_page = None
            else:
                st.session_state.expanded_page = page_name
                st.session_state.active_page = page_name
                st.session_state.active_section = sections[0]
            st.rerun()

        if is_expanded:
            for sec in sections:
                is_sec_active = is_page_active and st.session_state.active_section == sec
                if st.button(
                    f"**{sec}**" if is_sec_active else sec,
                    key=f"sub_{page_name}_{sec}",
                    icon=":material/deployed_code:",
                    use_container_width=True,
                    type="secondary",
                ):
                    st.session_state.active_page = page_name
                    st.session_state.active_section = sec
                    st.rerun()

    st.markdown(
        """<div class="sidebar-card">
            <b>⚡ Dual-Model Architecture</b><br>
            • <b>Model A (Full):</b> Y1 + Y2 GPAs<br>
            • <b>Model B (Early):</b> Y1 GPAs only
        </div>""",
        unsafe_allow_html=True,
    )
    st.markdown(
        """<div class="sidebar-card">
            <b>👥 Group H — UMPSA</b><br>
            • Vasanth Kumar (SD24080)<br>
            • Siti Nur Sabrina (SD24016)<br>
            • Wan Nurul Syamimie (SD24021)<br>
            • Muhamad Aiman (SD24009)
        </div>""",
        unsafe_allow_html=True,
    )

# Top Header Bar
st.markdown(
    """<div class="portal-topbar">
        <div class="topbar-brand">🎓 UMPSA-Care &nbsp;|&nbsp; AI Student Dropout Risk Prediction System</div>
        <div class="topbar-tag">BSD3513 • Group H</div>
    </div>""",
    unsafe_allow_html=True,
)

# Hero Banner
st.markdown(
    """<div class="portal-hero">
        <div class="hero-eyebrow">PENASIHAT AKADEMIK DECISION SUPPORT PORTAL</div>
        <div class="hero-title">UMPSA-Care: Student Academic Performance & Dropout Risk System</div>
        <div class="hero-pills">
            <span class="hero-pill-active">● ACTIVE v1.0</span>
            <span class="hero-pill">🏛️ Pusat Sains Matematik, UMPSA</span>
            <span class="hero-pill">🧠 RF • XGBoost • MLP</span>
            <span class="hero-pill">🔍 SHAP Explainable AI</span>
        </div>
    </div>""",
    unsafe_allow_html=True,
)

# Render Selected Sub-Section inside the White Portal Card
with st.container(border=True):
    page = st.session_state.active_page
    sec = st.session_state.active_section
    if page == "Data & Cohort Explorer":
        render_tab1(section=sec)
    elif page == "Single-Student Predictor":
        render_prediction_tab(section=sec)
    elif page == "AI Model Benchmark":
        render_tab3(section=sec)
    else:
        render_tab4(section=sec)

# Footer
st.markdown(
    """<div class="portal-footer">
        <div><span style="color:#0D9488; font-weight:900;">●</span> &nbsp;<b>UMPSA-Care AI</b> • Pusat Sains Matematik, UMPSA</div>
        <div style="color:#64748B;">BSD3513 Group H • Release 1.0</div>
    </div>""",
    unsafe_allow_html=True,
)
