from pathlib import Path
import pickle
import pandas as pd
import streamlit as st

# Works whether run directly or imported by a parent app
BASE_DIR = Path(__file__).resolve().parent.parent
MODELS_DIR = BASE_DIR / "models"
MODEL_A_PATH = MODELS_DIR / "model_a_best.pkl"
MODEL_B_PATH = MODELS_DIR / "model_b_best.pkl"
META_PATH = MODELS_DIR / "model_metadata.pkl"

# Identical encodings to src/data_pipeline.py
ENCODINGS = {
    "Adab_Point_Status": {"Green": 0, "Yellow": 1, "Red": 2},
    "Mental_Health_Status": {"Good": 0, "Moderate": 1, "Poor": 2},
    "Family_Financial_Status": {"B40": 0, "M40": 1, "T20": 2},
    "Cocurriculum_Module": {"Not Completed": 0, "Completed": 1},
    "College_Fee_Status": {"Paid": 0, "Overdue": 1},
}
PARENTS_CATEGORIES = ["Divorced", "Married", "Separated", "Widowed"]

# Default cut-offs (automatically loaded from model_metadata.pkl if present)
DEFAULT_LOW_UPPER = 0.30
DEFAULT_HIGH_LOWER = 0.70


@st.cache_resource
def load_artifacts():
    with open(MODEL_A_PATH, "rb") as f:
        model_a = pickle.load(f)
    with open(MODEL_B_PATH, "rb") as f:
        model_b = pickle.load(f)
    metadata = None
    if META_PATH.exists():
        with open(META_PATH, "rb") as f:
            metadata = pickle.load(f)
    return model_a, model_b, metadata


def classify_risk_band(prob: float, low_upper: float, high_lower: float) -> tuple[str, str]:
    if prob < low_upper:
        return "Low", "#1F8A70"
    if prob < high_lower:
        return "Moderate", "#D97706"
    return "High", "#C53030"


def derive_standing(cgpa: float) -> str:
    if cgpa >= 3.50:
        return "KC"
    if cgpa >= 2.00:
        return "KB"
    return "KG"


def encode_form_row(
    gpas: dict,
    adab: str,
    cocurr: str,
    fees: str,
    mental: str,
    family_income: str,
    parents_status: str,
    feature_names: list[str],
) -> pd.DataFrame:
    row = {
        **gpas,
        "Adab_Point_Status": ENCODINGS["Adab_Point_Status"][adab],
        "Cocurriculum_Module": ENCODINGS["Cocurriculum_Module"][cocurr],
        "College_Fee_Status": ENCODINGS["College_Fee_Status"][fees],
        "Family_Financial_Status": ENCODINGS["Family_Financial_Status"][family_income],
        "Mental_Health_Status": ENCODINGS["Mental_Health_Status"][mental],
    }
    for cat in PARENTS_CATEGORIES:
        row[f"Parents_Marital_Status_{cat}"] = 1 if parents_status == cat else 0
    return pd.DataFrame([row])[feature_names]


def build_advisor_advice(
    band: str,
    model_choice: str,
    gpas: dict,
    adab: str,
    cocurr: str,
    fees: str,
    mental: str,
    family_income: str,
    parents_status: str,
) -> list[str]:
    advice = []

    # 1. Urgency & follow-up cadence driven by risk band
    if band == "High":
        advice.append(
            "**Immediate intervention (within 1 week):** Arrange a mandatory 1-on-1 advising session, "
            "flag the student to the Programme Coordinator, and schedule bi-weekly check-ins."
        )
    elif band == "Moderate":
        advice.append(
            "**Proactive monitoring (within 2–3 weeks):** Hold a check-in before mid-semester assessments, "
            "set clear GPA/attendance targets, and reassess before finals."
        )
    else:
        advice.append(
            "**Standard advising:** Continue routine semester check-ins, reinforce good progress, "
            "and confirm upcoming core and graduation requirements."
        )

    # 2. Academic trajectory (matches EDA gpa_trend.png & cgpa_by_target.png)
    if model_choice == "Model A":
        cgpa = (
            5 * gpas["Y1S1_GPA"]
            + 6 * gpas["Y1S2_GPA"]
            + 5 * gpas["Y2S3_GPA"]
            + 5 * gpas["Y2S4_GPA"]
        ) / 21
        standing = derive_standing(cgpa)
        y2_change = ((gpas["Y2S3_GPA"] + gpas["Y2S4_GPA"]) / 2) - (
            (gpas["Y1S1_GPA"] + gpas["Y1S2_GPA"]) / 2
        )
        if standing == "KG":
            advice.append(
                f"**Academic standing alert (`KG`, est. CGPA {cgpa:.2f}):** Review failed subjects, "
                "plan repeat/reduced credit load, and assign peer tutoring."
            )
        if y2_change <= -0.30:
            advice.append(
                f"**Year 2 GPA decline ({y2_change:+.2f} vs Year 1):** Check for difficulties with core "
                "Year 2 courses, attendance, or external workload."
            )
    else:
        y1_avg = (5 * gpas["Y1S1_GPA"] + 6 * gpas["Y1S2_GPA"]) / 11
        y1_change = gpas["Y1S2_GPA"] - gpas["Y1S1_GPA"]
        if y1_avg < 2.00:
            advice.append(
                f"**Early-warning GPA alert (est. Year 1 Avg {y1_avg:.2f}):** Arrange foundational math "
                "and programming bridging support before Year 2 courses ramp up."
            )
        if y1_change <= -0.30:
            advice.append(
                f"**Early S1-to-S2 drop ({y1_change:+.2f}):** Address study habits and course load early."
            )

    # 3. Non-academic & welfare triggers (also catches high-CGPA outliers like SD24399)
    if mental == "Poor":
        advice.append(
            "**Mental health priority (73.0% historical dropout rate):** Offer a warm referral to "
            "university counselling / wellness services and discuss temporary workload flexibility."
        )
    elif mental == "Moderate":
        advice.append(
            "**Wellbeing check-in:** Ask about stress, sleep, and workload balance; share campus wellness resources."
        )

    if fees == "Overdue":
        b40_note = (
            " Prioritize emergency bursary, Zakat, or PTPTN restructuring given B40 household status."
            if family_income == "B40"
            else ""
        )
        advice.append(
            f"**Overdue fees (73.1% historical dropout rate):** Connect the student with Bursary / Financial Aid "
            f"for an installment plan before registration holds occur.{b40_note}"
        )
    elif family_income == "B40":
        advice.append(
            "**Financial support check:** Verify awareness of B40 scholarships, stipends, and campus aid."
        )

    if adab == "Red":
        advice.append(
            "**Adab status `Red` (75.4% historical dropout rate):** Coordinate with Student Affairs for a "
            "structured mentoring and adab-point recovery plan."
        )
    elif adab == "Yellow":
        advice.append(
            "**Adab status `Yellow`:** Agree on campus activities this semester to return to `Green`."
        )

    if cocurr == "Not Completed":
        advice.append(
            "**Co-curriculum incomplete:** Map out a semester to finish the module before graduation clearance."
        )

    if parents_status in {"Divorced", "Widowed", "Separated"}:
        advice.append(
            f"**Family support sensitivity (`{parents_status}`):** Check discreetly whether household or "
            "caregiving changes are affecting study time, housing, or finances."
        )

    return advice


def render_prediction_tab():
    """Drop this function inside any `with tab:` block in your team Streamlit app."""
    if not (MODEL_A_PATH.exists() and MODEL_B_PATH.exists()):
        st.error(
            "Model files not found in `models/`. Run `python src/train_models.py` first."
        )
        return

    model_a, model_b, metadata = load_artifacts()
    low_upper = (
        metadata["risk_cutoffs"]["low_upper"] if metadata else DEFAULT_LOW_UPPER
    )
    high_lower = (
        metadata["risk_cutoffs"]["high_lower"] if metadata else DEFAULT_HIGH_LOWER
    )

    st.header("Student Dropout Risk Predictor")
    st.markdown(
        f"**Risk band cut-offs:** **Low** `< {low_upper:.2f}` &nbsp;|&nbsp; "
        f"**Moderate** `{low_upper:.2f} to < {high_lower:.2f}` &nbsp;|&nbsp; "
        f"**High** `≥ {high_lower:.2f}` (predicted probability of `Dropout`)."
    )

    model_choice = st.radio(
        "Select Model",
        options=["Model A", "Model B"],
        format_func=lambda x: (
            "Model A — Full (Year 1 + Year 2 GPAs)"
            if x == "Model A"
            else "Model B — Early Warning (Year 1 GPAs only)"
        ),
        horizontal=True,
    )

    with st.form("dropout_risk_form"):
        st.subheader("Semester GPAs")
        if model_choice == "Model A":
            c1, c2, c3, c4 = st.columns(4)
            y1s1 = c1.number_input("Y1S1 GPA", 0.0, 4.0, 2.50, 0.01)
            y1s2 = c2.number_input("Y1S2 GPA", 0.0, 4.0, 2.50, 0.01)
            y2s3 = c3.number_input("Y2S3 GPA", 0.0, 4.0, 2.40, 0.01)
            y2s4 = c4.number_input("Y2S4 GPA", 0.0, 4.0, 2.30, 0.01)
        else:
            c1, c2 = st.columns(2)
            y1s1 = c1.number_input("Y1S1 GPA", 0.0, 4.0, 2.50, 0.01)
            y1s2 = c2.number_input("Y1S2 GPA", 0.0, 4.0, 2.50, 0.01)
            y2s3 = y2s4 = None
            st.caption("Model B evaluates Year 1 semester GPAs only.")

        st.subheader("Student Status & Background")
        s1, s2, s3 = st.columns(3)
        adab = s1.selectbox("Adab Point Status", ["Green", "Yellow", "Red"])
        cocurr = s2.selectbox("Co-curriculum Module", ["Completed", "Not Completed"])
        fees = s3.selectbox("College Fee Status", ["Paid", "Overdue"])

        s4, s5, s6 = st.columns(3)
        mental = s4.selectbox("Mental Health Status", ["Good", "Moderate", "Poor"])
        family_income = s5.selectbox("Family Income Tier", ["T20", "M40", "B40"])
        parents_status = s6.selectbox(
            "Parents' Marital Status", ["Married", "Divorced", "Widowed", "Separated"]
        )

        submitted = st.form_submit_button("Predict Dropout Risk", type="primary")

    if submitted:
        if model_choice == "Model A":
            gpas = {"Y1S1_GPA": y1s1, "Y1S2_GPA": y1s2, "Y2S3_GPA": y2s3, "Y2S4_GPA": y2s4}
            active_model = model_a
            meta_key = "model_a"
            fallback_cols = [
                "Y1S1_GPA", "Y1S2_GPA", "Y2S3_GPA", "Y2S4_GPA",
                "Adab_Point_Status", "Cocurriculum_Module", "College_Fee_Status",
                "Family_Financial_Status", "Mental_Health_Status",
                "Parents_Marital_Status_Divorced", "Parents_Marital_Status_Married",
                "Parents_Marital_Status_Separated", "Parents_Marital_Status_Widowed",
            ]
        else:
            gpas = {"Y1S1_GPA": y1s1, "Y1S2_GPA": y1s2}
            active_model = model_b
            meta_key = "model_b"
            fallback_cols = [
                "Y1S1_GPA", "Y1S2_GPA",
                "Adab_Point_Status", "Cocurriculum_Module", "College_Fee_Status",
                "Family_Financial_Status", "Mental_Health_Status",
                "Parents_Marital_Status_Divorced", "Parents_Marital_Status_Married",
                "Parents_Marital_Status_Separated", "Parents_Marital_Status_Widowed",
            ]

        feature_names = (
            metadata["models"][meta_key]["feature_names"]
            if metadata and meta_key in metadata.get("models", {})
            else fallback_cols
        )
        input_df = encode_form_row(
            gpas, adab, cocurr, fees, mental, family_income, parents_status, feature_names
        )

        dropout_prob = float(active_model.predict_proba(input_df)[0, 1])
        band, color = classify_risk_band(dropout_prob, low_upper, high_lower)

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Dropout Probability", f"{dropout_prob * 100:.1f}%")
        m2.metric("Graduate Probability", f"{(1 - dropout_prob) * 100:.1f}%")
        m3.markdown(
            f"<div style='padding:10px;border-radius:8px;background:{color};color:white;text-align:center;'>"
            f"<div style='font-size:0.85rem;'>Risk Band</div>"
            f"<div style='font-size:1.5rem;font-weight:700;'>{band}</div></div>",
            unsafe_allow_html=True,
        )
        if model_choice == "Model A":
            est_cgpa = (5 * y1s1 + 6 * y1s2 + 5 * y2s3 + 5 * y2s4) / 21
            m4.metric("Est. CGPA (Standing)", f"{est_cgpa:.2f} ({derive_standing(est_cgpa)})")
        else:
            est_y1 = (5 * y1s1 + 6 * y1s2) / 11
            m4.metric("Est. Year 1 GPA (Standing)", f"{est_y1:.2f} ({derive_standing(est_y1)})")

        st.progress(min(max(dropout_prob, 0.0), 1.0))

        st.subheader("Advice for the Academic Advisor")
        for tip in build_advisor_advice(
            band, model_choice, gpas, adab, cocurr, fees, mental, family_income, parents_status
        ):
            st.markdown(f"- {tip}")

        if metadata and meta_key in metadata.get("models", {}):
            st.caption(
                f"Active model: **{metadata['models'][meta_key]['winner']}** "
                "(5-fold GridSearchCV scoring F1 for Dropout, SMOTE inside imblearn Pipeline)."
            )

    if metadata and metadata.get("models"):
        with st.expander("Model Comparison (RF vs XGBoost — 5-Fold CV & Holdout Test)"):
            rows = []
            for mdata in metadata["models"].values():
                for algo, info in mdata["comparison"].items():
                    hm = info["holdout_metrics"]
                    rows.append(
                        {
                            "Stage": mdata["label"],
                            "Algorithm": algo + (" ★" if algo == mdata["winner"] else ""),
                            "CV F1 (Dropout)": info["cv_f1_dropout"],
                            "Test F1 (Dropout)": hm["f1_dropout"],
                            "Precision": hm["precision_dropout"],
                            "Recall": hm["recall_dropout"],
                            "ROC-AUC": hm["roc_auc"],
                            "PR-AUC": hm["pr_auc"],
                        }
                    )
            st.dataframe(pd.DataFrame(rows), hide_index=True)


if __name__ == "__main__":
    st.set_page_config(page_title="UMPSA Care AI — Dropout Risk Predictor", layout="wide")
    tab1, = st.tabs(["Dropout Risk Predictor"])
    with tab1:
        render_prediction_tab()