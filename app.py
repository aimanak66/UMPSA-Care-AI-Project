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

PAGE_ICONS = {
    "Data & Cohort Explorer": ":material/bar_chart:",
    "Single-Student Predictor": ":material/person_search:",
    "AI Model Benchmark": ":material/model_training:",
    "SHAP XAI & Batch Screener": ":material/insights:",
}

if "active_page" not in st.session_state:
    st.session_state.active_page = "Data & Cohort Explorer"
if "active_section" not in st.session_state:
    st.session_state.active_section = MENU[st.session_state.active_page][0]
if "expanded_page" not in st.session_state:
    st.session_state.expanded_page = "Data & Cohort Explorer"
if "mini_sidebar" not in st.session_state:
    st.session_state.mini_sidebar = False

is_mini = st.session_state.mini_sidebar
sidebar_width = "68px" if is_mini else "300px"

st.markdown(
    '<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet">',
    unsafe_allow_html=True,
)

st.markdown(
    f"""<style>
:root {{
    --font: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
}}
html, body, .stApp, h1, h2, h3, h4, h5, h6, p, label, button, input, select, textarea, li, td, th,
[data-testid="stMarkdownContainer"],
[data-testid="stMetricValue"],
[data-testid="stMetricLabel"] {{
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
}}
.stApp {{ background-color: #F3F6FA; }}

/* Full-width Navy Top Header Bar with Gold Bottom Border */
header[data-testid="stHeader"] {{
    background: #103D85 !important;
    border-bottom: 4px solid #FACC15 !important;
    height: 3.6rem !important;
    z-index: 999 !important;
    position: fixed !important;
    top: 0 !important;
    left: 0 !important;
    right: 0 !important;
}}
header[data-testid="stHeader"]::before {{
    content: "🎓  UMPSA-Care AI";
    position: absolute;
    left: 4.2rem;
    top: 50%;
    transform: translateY(-50%);
    color: #FFFFFF;
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 1.2rem;
    font-weight: 800;
    letter-spacing: -0.01em;
    pointer-events: none;
}}
header[data-testid="stHeader"]::after {{
    content: "BSD3513 • Group H";
    position: absolute;
    right: 1.5rem;
    top: 50%;
    transform: translateY(-50%);
    color: #FFFFFF;
    background: rgba(255, 255, 255, 0.16);
    padding: 0.25rem 0.85rem;
    border-radius: 999px;
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 0.8rem;
    font-weight: 600;
    pointer-events: none;
}}

/* Hide Streamlit's native sidebar toggle & top-right toolbar */
[data-testid="stSidebarCollapseButton"],
button[data-testid="stExpandSidebarButton"],
[data-testid="stToolbarActions"],
[data-testid="stMainMenu"],
[data-testid="stAppDeployButton"] {{
    display: none !important;
}}

/* Sidebar width dynamically switches between Full (290px) and Mini Icon Rail (72px) */
section[data-testid="stSidebar"] {{
    background-color: #E8F5F5 !important;
    border-right: 3px solid #0D9488 !important;
    top: 3.6rem !important;
    height: calc(100vh - 3.6rem) !important;
    width: {sidebar_width} !important;
    min-width: {sidebar_width} !important;
    max-width: {sidebar_width} !important;
    z-index: 1000 !important;
    transition: width 0.2s ease !important;
}}
[data-testid="stSidebarHeader"] {{
    height: 0.5rem !important;
    padding: 0 !important;
    margin: 0 !important;
}}
[data-testid="stSidebarUserContent"] {{
    padding: {"0.5rem 0px" if is_mini else "0.5rem 0.85rem"} !important;
}}
section[data-testid="stSidebar"] .stButton {{
    display: flex !important;
    justify-content: center !important;
}}


/* Pin Custom Toggle Button (☰ / ✕) to the exact top-left of the Navy Bar */
section[data-testid="stSidebar"] .st-key-toggle_mini_sidebar button {{
    position: fixed !important;
    top: 0.55rem !important;
    left: 9px !important;
    z-index: 10000 !important;
    width: 2.3rem !important;
    height: 2.3rem !important;
    min-height: 2.3rem !important;
    padding: 0 !important;
    margin: 0 !important;
    border: 1.5px solid rgba(255, 255, 255, 0.85) !important;
    border-radius: 10px !important;
    background: rgba(255, 255, 255, 0.12) !important;
    color: #FFFFFF !important;
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    box-shadow: none !important;
}}
section[data-testid="stSidebar"] .st-key-toggle_mini_sidebar button:hover {{
    background: rgba(255, 255, 255, 0.24) !important;
}}
section[data-testid="stSidebar"] .st-key-toggle_mini_sidebar button p {{
    justify-content: center !important;
    color: #FFFFFF !important;
    font-size: 1.15rem !important;
    font-weight: 700 !important;
}}

/* Main content padding */
.block-container {{
    padding-top: 4.4rem !important;
    padding-left: 1.5rem !important;
    padding-right: 1.5rem !important;
    padding-bottom: 2rem !important;
}}

/* Inline pill badges for markdown code tags */
code {{
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    background-color: #E6F4F8 !important;
    color: #0F3D82 !important;
    font-weight: 700 !important;
    font-size: 0.85em !important;
    padding: 0.14rem 0.48rem !important;
    border-radius: 6px !important;
    border: 1px solid #CBE6F0 !important;
}}

/* Hero Banner */
.portal-hero {{
    background: linear-gradient(120deg, #0B357A 0%, #1657A8 60%, #0D9488 100%);
    border-radius: 16px;
    padding: 1.25rem 1.7rem;
    margin-bottom: 1.1rem;
    color: #FFFFFF;
    box-shadow: 0 8px 20px rgba(16, 61, 133, 0.16);
}}
.hero-eyebrow {{
    color: #FACC15;
    font-size: 0.74rem;
    font-weight: 800;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    margin-bottom: 0.2rem;
}}
.hero-title {{
    font-size: 1.5rem;
    font-weight: 800;
    color: #FFFFFF;
    margin: 0 0 0.55rem 0;
    letter-spacing: -0.02em;
}}
.hero-pills {{ display: flex; flex-wrap: wrap; gap: 0.45rem; }}
.hero-pill {{
    background: rgba(255, 255, 255, 0.16);
    border: 1px solid rgba(255, 255, 255, 0.28);
    color: #FFFFFF;
    padding: 0.22rem 0.75rem;
    border-radius: 999px;
    font-size: 0.75rem;
    font-weight: 600;
}}
.hero-pill-active {{
    background: #FFFFFF;
    color: #0F3D82;
    padding: 0.22rem 0.75rem;
    border-radius: 999px;
    font-size: 0.75rem;
    font-weight: 800;
}}

/* Sidebar Navigation Buttons */
section[data-testid="stSidebar"] .stButton > button {{
    width: {"44px" if is_mini else "100%"} !important;
    min-width: {"46px" if is_mini else "100%"} !important;
    max-width: {"46px" if is_mini else "100%"} !important;
    height: {"44px" if is_mini else "auto"} !important;
    min-height: {"44px" if is_mini else "auto"} !important;
    margin: {"0 auto" if is_mini else "0"} !important;
    position: relative !important;
    display: flex !important;
    justify-content: {"center" if is_mini else "flex-start"} !important;
    align-items: center !important;
    text-align: {"center" if is_mini else "left"} !important;
    background: transparent !important;
    border: none !important;
    border-left: 4px solid transparent !important;
    border-radius: 12px !important;
    color: #0F3D82 !important;
    font-weight: 600 !important;
    font-size: 0.88rem !important;
    padding: {"0" if is_mini else "0.46rem 2rem 0.46rem 0.75rem"} !important;
    box-shadow: none !important;
    white-space: normal !important;
}}

section[data-testid="stSidebar"] .stButton > button > div {{
    display: flex !important;
    justify-content: {"center" if is_mini else "flex-start"} !important;
    width: 100% !important;
}}
section[data-testid="stSidebar"] .stButton > button [data-testid="stMarkdownContainer"] {{
    flex: 1 !important;
    width: 100% !important;
}}
section[data-testid="stSidebar"] .stButton > button p {{
    display: flex !important;
    justify-content: space-between !important;
    align-items: center !important;
    width: 100% !important;
    text-align: left !important;
    margin: 0 !important;
}}
section[data-testid="stSidebar"] .stButton > button p span {{
    position: absolute !important;
    right: 0.75rem !important;
    top: 50% !important;
    transform: translateY(-50%) !important;
}}
section[data-testid="stSidebar"] .stButton > button:hover {{
    background: rgba(255, 255, 255, 0.65) !important;
}}
section[data-testid="stSidebar"] .stButton > button[kind="primary"] {{
    background: #FFFFFF !important;
    border-left: 4px solid #0D9488 !important;
    color: #0F3D82 !important;
    font-weight: 800 !important;
    box-shadow: 0 3px 10px rgba(15, 61, 130, 0.08) !important;
}}
/* Remove top empty gap from the pinned toggle button wrapper */
section[data-testid="stSidebar"] .st-key-toggle_mini_sidebar {{
    height: 0 !important;
    margin: 0 !important;
    padding: 0 !important;
}}
section[data-testid="stSidebar"] [data-testid="stVerticalBlock"] {{
    gap: {"0.25rem" if is_mini else "0.5rem"} !important;
}}

/* MyGading Mini Rail: clean borderless icons + crisp white active square with teal left bar */
section[data-testid="stSidebar"] .stButton > button {{
    border: none !important;
    background: transparent !important;
    aspect-ratio: {"1 / 1" if is_mini else "auto"} !important;
    width: {"52px" if is_mini else "100%"} !important;
    height: {"52px" if is_mini else "auto"} !important;
}}
section[data-testid="stSidebar"] .stButton > button[kind="primary"] {{
    background: #FFFFFF !important;
    color: #0D9488 !important;
    border-left: 4px solid #0D9488 !important;
    border-radius: 12px !important;
    box-shadow: 0 3px 10px rgba(15, 61, 130, 0.08) !important;
}}

.sidebar-card {{
    background: #FFFFFF;
    border-left: 4px solid #0D9488;
    border-radius: 12px;
    padding: 0.7rem 0.85rem;
    margin-top: 0.75rem;
    box-shadow: 0 2px 8px rgba(15, 61, 130, 0.06);
    color: #0F3D82;
    font-size: 0.8rem;
    line-height: 1.5;
}}

/* Main Content White Portal Card */
div[data-testid="stVerticalBlockBorderWrapper"] {{
    background: #FFFFFF;
    border: 1px solid #E2E8F0 !important;
    border-top: 3px solid #0D9488 !important;
    border-radius: 16px !important;
    padding: 1.25rem 1.5rem !important;
    box-shadow: 0 4px 16px rgba(15, 23, 42, 0.05);
}}
h1, h2, h3 {{ color: #0F3D82 !important; font-weight: 800 !important; }}

/* Equal-Height KPI Metric Cards */
div[data-testid="stMetric"] {{
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-left: 4px solid #0D9488;
    border-radius: 14px;
    padding: 0.9rem 1.1rem;
    box-shadow: 0 3px 10px rgba(15, 23, 42, 0.05);
    min-height: 125px !important;
    display: flex !important;
    flex-direction: column !important;
    justify-content: center !important;
}}
div[data-testid="stMetricLabel"] {{ color: #475569; font-weight: 600; font-size: 0.84rem; }}
div[data-testid="stMetricValue"] {{ color: #0F3D82; font-weight: 800; }}

/* Styled Tables */
div[data-testid="stDataFrame"],
div[data-testid="stTable"] {{
    border: 1px solid #CBD5E1;
    border-radius: 12px;
    overflow: hidden;
    box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
}}
div[data-testid="stTable"] thead tr th {{
    background-color: #E6F4F8 !important;
    color: #0F3D82 !important;
    font-weight: 700 !important;
    text-transform: uppercase;
    font-size: 0.78rem !important;
}}

/* Equal-Height Graph & Image Cards */
div[data-testid="stImage"],
div[data-testid="stFullScreenFrame"] > div {{
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 14px;
    padding: 0.6rem;
    box-shadow: 0 3px 10px rgba(15, 23, 42, 0.04);
}}
div[data-testid="stImage"] {{
    height: 100% !important;
    min-height: 410px !important;
    display: flex !important;
    flex-direction: column !important;
    justify-content: space-between !important;
}}

.stDownloadButton > button[kind="primary"],
.stFormSubmitButton > button[kind="primary"] {{
    background-color: #0D9488 !important;
    color: #FFFFFF !important;
    border: none !important;
    font-weight: 700 !important;
    border-radius: 10px !important;
}}
.portal-footer {{
    margin-top: 1.5rem;
    padding-top: 0.85rem;
    border-top: 1px solid #CBD5E1;
    display: flex;
    justify-content: space-between;
    align-items: center;
    color: #0F3D82;
    font-size: 0.85rem;
}}
/* Remove top empty space in sidebar */
[data-testid="stSidebarHeader"] {{ display: none !important; }}
[data-testid="stSidebarUserContent"] {{
    padding-top: 0.5rem !important;
    padding-left: {"11px" if is_mini else "0.75rem"} !important;
    padding-right: {"11px" if is_mini else "0.75rem"} !important;
}}

/* Full sidebar mode: semua item 1 baris, rata kiri, tinggi seragam 42px */
section[data-testid="stSidebar"] .stButton {{
    display: block !important;
    width: 100% !important;
}}
section[data-testid="stSidebar"] [class*="st-key-nav_"] button,
section[data-testid="stSidebar"] [class*="st-key-sub_"] button {{
    width: 100% !important;
    height: 42px !important;
    min-height: 42px !important;
    justify-content: flex-start !important;
    white-space: nowrap !important;
    font-size: 0.85rem !important;
    padding: 0 2.1rem 0 0.75rem !important;
}}
section[data-testid="stSidebar"] [class*="st-key-nav_"] button > div,
section[data-testid="stSidebar"] [class*="st-key-sub_"] button > div {{
    justify-content: flex-start !important;
    text-align: left !important;
}}


/* Mini sidebar mode: 100% SEGI EMPAT SAMA (46x46), tiada border kelabu, aktif putih + bar teal */
section[data-testid="stSidebar"] [class*="st-key-mini_"] .stButton {{
    display: flex !important;
    justify-content: center !important;
}}
section[data-testid="stSidebar"] [class*="st-key-mini_"] button {{
    width: 37px !important;
    min-width: 37px !important;
    max-width: 37px !important;
    height: 37px !important;
    min-height: 37px !important;
    max-height: 37px !important;
    margin: 0 0 0 11px !important;
    padding: 0 !important;
    border: none !important;
    background: transparent !important;
    color: #0F3D82 !important;
    border-radius: 12px !important;
}}
section[data-testid="stSidebar"] [class*="st-key-mini_"] button[kind="primary"] {{
    background: #FFFFFF !important;
    color: #0D9488 !important;
    border-left: 4px solid #0D9488 !important;
    box-shadow: 0 3px 10px rgba(15, 61, 130, 0.08) !important;
}}

/* Keep ✕ / ☰ toggle button locked at top-left of the Navy Bar */
section[data-testid="stSidebar"] .st-key-toggle_mini_sidebar button {{
    position: fixed !important;
    top: 0.6rem !important;
    left: 0.85rem !important;
    width: 2.3rem !important;
    min-width: 2.3rem !important;
    max-width: 2.3rem !important;
    height: 2.3rem !important;
    min-height: 2.3rem !important;
    padding: 0 !important;
    border: 1.5px solid rgba(255, 255, 255, 0.85) !important;
    border-radius: 10px !important;
    background: rgba(255, 255, 255, 0.12) !important;
    color: #FFFFFF !important;
    z-index: 10000 !important;
}}
section[data-testid="stSidebar"] .st-key-toggle_mini_sidebar button,
section[data-testid="stSidebar"] .st-key-toggle_mini_sidebar button > div,
section[data-testid="stSidebar"] .st-key-toggle_mini_sidebar button p {{
    justify-content: center !important;
    text-align: center !important;
}}
section[data-testid="stSidebar"] [class*="st-key-mini_"] {{
    transform: translateX(3px) !important;
}}
{"" if is_mini else '''
section[data-testid="stSidebar"] [data-testid="stVerticalBlock"],
section[data-testid="stSidebar"] [data-testid="stElementContainer"],
section[data-testid="stSidebar"] .stButton {
    width: 100% !important;
    align-items: stretch !important;
}
section[data-testid="stSidebar"] .stButton > button {
    width: 100% !important;
    display: flex !important;
    justify-content: flex-start !important;
    position: relative !important;
    padding: 0 2.4rem 0 0.85rem !important;
}
section[data-testid="stSidebar"] .stButton > button div,
section[data-testid="stSidebar"] .stButton > button p {
    text-align: left !important;
    justify-content: flex-start !important;
}
section[data-testid="stSidebar"] .stButton > button p [data-testid="stIconMaterial"] {
    position: absolute !important;
    right: 0.75rem !important;
}
section[data-testid="stSidebar"] .st-key-toggle_mini_sidebar .stButton > button {
    position: fixed !important;
    width: 2.3rem !important;
    justify-content: center !important;
    padding: 0 !important;
}
section[data-testid="stSidebar"] .st-key-toggle_mini_sidebar .stButton > button div,
section[data-testid="stSidebar"] .st-key-toggle_mini_sidebar .stButton > button p {
    justify-content: center !important;
    text-align: center !important;
}
'''}

</style>""",
    unsafe_allow_html=True,
)

# Left Sidebar (Full Menu OR Mini Icon-Only Rail)
with st.sidebar:
    # Custom ☰ / ✕ Toggle Button pinned to Top-Left of the Navy Bar
    if st.button(
        "☰" if is_mini else "✕",
        key="toggle_mini_sidebar",
    ):
        st.session_state.mini_sidebar = not is_mini
        st.rerun()

    if is_mini:
        # MyGading-style Mini Icon-Only Rail (auto-expands sidebar on click)
        for page_name, sections in MENU.items():
            is_page_active = st.session_state.active_page == page_name
            if st.button(
                "",
                key=f"mini_{page_name}",
                icon=PAGE_ICONS[page_name],
                help=page_name,
                use_container_width=False,
                type="primary" if is_page_active else "secondary",
            ):
                st.session_state.active_page = page_name
                st.session_state.active_section = sections[0]
                st.session_state.expanded_page = page_name
                st.session_state.mini_sidebar = False
                st.rerun()

    else:
        # Full Expandable Sidebar Navigation
        for page_name, sections in MENU.items():
            is_page_active = st.session_state.active_page == page_name
            is_expanded = st.session_state.expanded_page == page_name
            arrow = " :material/keyboard_arrow_down:" if is_expanded else " :material/chevron_right:"

            if st.button(
                f"{page_name}{arrow}",
                key=f"nav_{page_name}",
                icon=PAGE_ICONS[page_name],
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