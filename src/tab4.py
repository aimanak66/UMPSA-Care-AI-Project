import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from src.explainability_batch import (
    ASSETS_DIR,
    SAMPLE_BATCH_PATH,
    compute_local_shap,
    load_model_and_meta,
    score_batch_dataframe,
)


def _style_risk_band(val: str) -> str:
    colors = {
        "High": "background-color: #FEE2E2; color: #991B1B; font-weight: 700;",
        "Moderate": "background-color: #FEF3C7; color: #92400E; font-weight: 700;",
        "Low": "background-color: #D1FAE5; color: #065F46; font-weight: 700;",
    }
    return colors.get(val, "")


def render_tab4(section: str = "All"):
    st.header("Explainable AI (SHAP) & Batch Cohort Screener")
    st.caption(
        "Understand global dropout risk drivers with SHAP and screen an entire cohort CSV "
        "with per-student explanations for Penasihat Akademik."
    )

    model_choice = st.radio(
        "Select AI Model Version",
        options=["Model A", "Model B"],
        format_func=lambda x: (
            "Model A — Full (Year 1 + Year 2 GPAs)"
            if x == "Model A"
            else "Model B — Early Warning (Year 1 GPAs only)"
        ),
        horizontal=True,
        key="tab4_model_choice",
    )
    model_key = "model_a" if model_choice == "Model A" else "model_b"
    suffix = "a" if model_choice == "Model A" else "b"

    _, metadata = load_model_and_meta(model_key)
    winner_name = metadata["models"][model_key]["winner"] if metadata else "Tree Model"

    # SECTION 1: GLOBAL SHAP EXPLAINABILITY
    if section in ("All", "Global SHAP Importance"):
        st.subheader(f"Global SHAP Feature Importance ({model_choice} — {winner_name})")
        shap_summary_path = ASSETS_DIR / f"shap_summary_{suffix}.png"
        shap_bar_path = ASSETS_DIR / f"shap_bar_{suffix}.png"

        if shap_summary_path.exists() and shap_bar_path.exists():
            c1, c2 = st.columns(2)
            with c1:
                st.image(str(shap_summary_path), caption="SHAP Beeswarm: Red = High feature value, Blue = Low feature value")
            with c2:
                st.image(str(shap_bar_path), caption="Mean |SHAP| Impact on Dropout Risk")
        else:
            st.warning("SHAP plots not found in `assets/`. Run `python src/explainability_batch.py` first.")

        with st.expander("How to interpret these SHAP charts (for Academic Advisors)", expanded=False):
            st.markdown(
                "- **Positive SHAP value (right of 0):** Pushes the student's prediction toward **Dropout**.\n"
                "- **Negative SHAP value (left of 0):** Pushes the student's prediction toward **Graduate**.\n"
                "- **Color:** Red dots indicate higher values (e.g., `Red` Adab status, `Overdue` fees, `Poor` mental health, or high GPA); "
                "blue dots indicate lower values (e.g., low GPA pushes risk strongly to the right)."
            )

    # SECTION 2 & 3: BATCH COHORT CSV SCREENER + INDIVIDUAL DRILL-DOWN
    if section in ("All", "Batch Cohort CSV Screener", "Individual SHAP Drill-Down"):
        col_up, col_tpl = st.columns([3, 1])
        with col_up:
            uploaded_file = st.file_uploader(
                "Upload a UMPSA Student Cohort CSV",
                type=["csv"],
                key="tab4_csv_upload",
                help="CSV must include semester GPAs and student status columns (download sample template on the right).",
            )
        with col_tpl:
            st.markdown("<div style='height: 28px;'></div>", unsafe_allow_html=True)
            if SAMPLE_BATCH_PATH.exists():
                st.download_button(
                    label="Download Sample CSV",
                    data=SAMPLE_BATCH_PATH.read_bytes(),
                    file_name="sample_umpsa_batch.csv",
                    mime="text/csv",
                    use_container_width=True,
                )

        use_sample = st.checkbox(
            "Use built-in 25-student UMPSA sample cohort for quick demo",
            value=(uploaded_file is None),
            key="tab4_use_sample",
        )

        raw_df = None
        if uploaded_file is not None:
            raw_df = pd.read_csv(uploaded_file)
        elif use_sample and SAMPLE_BATCH_PATH.exists():
            raw_df = pd.read_csv(SAMPLE_BATCH_PATH)

        if raw_df is None:
            st.info("Upload a cohort CSV or check the sample cohort box above to run batch screening.")
            return

        try:
            scored_df, X_encoded = score_batch_dataframe(raw_df, model_key=model_key)
        except ValueError as err:
            st.error(f"CSV Validation Error: {err}")
            return

        if section in ("All", "Batch Cohort CSV Screener"):
            st.subheader("Batch Cohort CSV Screener")
            total_n = len(scored_df)
            high_n = int((scored_df["Risk_Band"] == "High").sum())
            mod_n = int((scored_df["Risk_Band"] == "Moderate").sum())
            low_n = int((scored_df["Risk_Band"] == "Low").sum())
            avg_prob = scored_df["Dropout_Risk_%"].mean()

            k1, k2, k3, k4, k5 = st.columns(5)
            k1.metric("Students Screened", total_n)
            k2.metric("High Risk", high_n, delta=f"{high_n / total_n:.0%} of cohort", delta_color="inverse")
            k3.metric("Moderate Risk", mod_n)
            k4.metric("Low Risk", low_n)
            k5.metric("Avg Dropout Risk", f"{avg_prob:.1f}%")

            f1, f2 = st.columns([2, 1])
            selected_bands = f1.multiselect(
                "Filter by Risk Band",
                options=["High", "Moderate", "Low"],
                default=["High", "Moderate", "Low"],
                key="tab4_band_filter",
            )
            min_prob = f2.slider(
                "Minimum Dropout Risk (%)",
                min_value=0,
                max_value=100,
                value=0,
                step=5,
                key="tab4_min_prob",
            )

            filtered = scored_df[
                (scored_df["Risk_Band"].isin(selected_bands))
                & (scored_df["Dropout_Risk_%"] >= min_prob)
            ].sort_values("Dropout_Probability", ascending=False)

            display_cols = [
                "Student_ID", "Dropout_Risk_%", "Risk_Band", "Predicted_Outcome",
                "Recommended_Action", "Y1S1_GPA", "Y1S2_GPA",
                "Adab_Point_Status", "College_Fee_Status", "Mental_Health_Status",
            ]
            display_cols = [c for c in display_cols if c in filtered.columns]

            st.dataframe(
                filtered[display_cols].style.map(_style_risk_band, subset=["Risk_Band"]).format({"Dropout_Risk_%": "{:.1f}%"}),
                use_container_width=True,
                hide_index=True,
            )

            st.download_button(
                label=f"Download Filtered Student List ({len(filtered)} students) as CSV",
                data=filtered.to_csv(index=False).encode("utf-8"),
                file_name=f"umpsa_care_flagged_{model_key}.csv",
                mime="text/csv",
                type="primary",
            )

        if section in ("All", "Individual SHAP Drill-Down"):
            st.subheader("Individual Student SHAP Drill-Down")
            sorted_df = scored_df.sort_values("Dropout_Probability", ascending=False)
            student_ids = sorted_df["Student_ID"].astype(str).tolist()
            selected_id = st.selectbox(
                "Select a student from the screened list to explain their risk score:",
                options=student_ids,
                key="tab4_student_select",
            )

            row_pos = scored_df.index[scored_df["Student_ID"].astype(str) == selected_id][0]
            student_row = scored_df.loc[row_pos]
            contrib_df = compute_local_shap(model_key, X_encoded, int(scored_df.index.get_loc(row_pos)))

            left_col, right_col = st.columns([1.2, 1.8])
            with left_col:
                st.markdown(f"### Student `{selected_id}`")
                st.metric("Predicted Dropout Risk", f"{student_row['Dropout_Risk_%']:.1f}%")
                st.markdown(f"**Risk Band:** `{student_row['Risk_Band']}`")
                st.markdown(f"**Action:** {student_row['Recommended_Action']}")

                top_risk = contrib_df[contrib_df["SHAP_Impact"] > 0].head(3)
                if not top_risk.empty:
                    st.markdown("**Top Risk-Increasing Factors:**")
                    for _, r in top_risk.iterrows():
                        st.markdown(f"- `{r['Feature']}` (`+{r['SHAP_Impact']:.3f}`)")

            with right_col:
                top8 = contrib_df.head(8).iloc[::-1]
                colors = ["#DC2626" if v > 0 else "#059669" for v in top8["SHAP_Impact"]]
                fig, ax = plt.subplots(figsize=(7, 3.8))
                ax.barh(top8["Feature"], top8["SHAP_Impact"], color=colors)
                ax.axvline(0, color="#374151", linewidth=1)
                ax.set_xlabel("SHAP Contribution (+ Increases Dropout Risk | - Reduces Risk)")
                ax.set_title(f"Why was {selected_id} scored at {student_row['Dropout_Risk_%']:.1f}%?")
                ax.grid(axis="x", linestyle="--", alpha=0.4)
                plt.tight_layout()
                st.pyplot(fig)
                plt.close(fig)


if __name__ == "__main__":
    st.set_page_config(page_title="UMPSA-Care — Tab 4 SHAP & Batch Screener", layout="wide")
    render_tab4()