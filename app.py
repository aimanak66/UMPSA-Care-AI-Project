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

# Sidebar overview
with st.sidebar:
    st.title("🎓 UMPSA-Care AI")
    st.caption("BSD3513 Introduction to Artificial Intelligence • Group H")
    st.markdown(
        """
        **Student Academic Performance & Dropout Risk Prediction System**
        for *Penasihat Akademik* (UMPSA).

        **Dual-Model Architecture:**
        - **Model A (Full):** Year 1 + Year 2 GPAs + Profile
        - **Model B (Early Warning):** Year 1 GPAs + Profile only
        """
    )
    st.divider()
    st.markdown(
        """
        **Group H (UMPSA):**
        - Vasanth Kumar (SD24080) — Tab 1
        - Siti Nur Sabrina (SD24016) — Tab 2
        - Wan Nurul Syamimie (SD24021) — Tab 3
        - Muhamad Aiman (SD24009) — Tab 4 & App
        """
    )
    st.info("Note: Built on a 500-student synthetic UMPSA benchmark dataset.")

# Main Header
st.title("🎓 UMPSA-Care: AI Student Dropout Risk Prediction System")
st.markdown(
    "Empowering *Penasihat Akademik* with early-warning AI predictions, multi-model benchmarking, "
    "and Explainable AI (SHAP) cohort screening."
)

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
