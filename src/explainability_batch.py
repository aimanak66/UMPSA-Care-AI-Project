from pathlib import Path
import pickle
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import shap

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
MODELS_DIR = BASE_DIR / "models"
ASSETS_DIR = BASE_DIR / "assets"

SPLITS_PATH = DATA_DIR / "processed_splits.pkl"
RAW_CSV_PATH = DATA_DIR / "Student Academic Performance .csv"
SAMPLE_BATCH_PATH = DATA_DIR / "sample_umpsa_batch.csv"
META_PATH = MODELS_DIR / "model_metadata.pkl"

ENCODINGS = {
    "Adab_Point_Status": {"Green": 0, "Yellow": 1, "Red": 2},
    "Mental_Health_Status": {"Good": 0, "Moderate": 1, "Poor": 2},
    "Family_Financial_Status": {"B40": 0, "M40": 1, "T20": 2},
    "Cocurriculum_Module": {"Not Completed": 0, "Completed": 1},
    "College_Fee_Status": {"Paid": 0, "Overdue": 1},
}
PARENTS_CATEGORIES = ["Divorced", "Married", "Separated", "Widowed"]

READABLE_LABELS = {
    "Y1S1_GPA": "Y1S1 GPA",
    "Y1S2_GPA": "Y1S2 GPA",
    "Y2S3_GPA": "Y2S3 GPA",
    "Y2S4_GPA": "Y2S4 GPA",
    "Adab_Point_Status": "Adab Point Status",
    "Cocurriculum_Module": "Co-curriculum Module",
    "College_Fee_Status": "College Fee Status",
    "Family_Financial_Status": "Family Income Tier",
    "Mental_Health_Status": "Mental Health Status",
    "Parents_Marital_Status_Divorced": "Parents: Divorced",
    "Parents_Marital_Status_Married": "Parents: Married",
    "Parents_Marital_Status_Separated": "Parents: Separated",
    "Parents_Marital_Status_Widowed": "Parents: Widowed",
}

DEFAULT_LOW_UPPER = 0.30
DEFAULT_HIGH_LOWER = 0.70


def load_model_and_meta(model_key: str = "model_a"):
    """Load ImbPipeline model ('model_a' or 'model_b') and metadata."""
    pkl_path = MODELS_DIR / f"{model_key}_best.pkl"
    if not pkl_path.exists():
        raise FileNotFoundError(f"Model not found: {pkl_path}")
    with open(pkl_path, "rb") as f:
        model = pickle.load(f)

    metadata = None
    if META_PATH.exists():
        with open(META_PATH, "rb") as f:
            metadata = pickle.load(f)
    return model, metadata


def _extract_positive_shap(shap_values) -> np.ndarray:
    """Normalize SHAP output across RF (list / 3D array) and XGBoost (2D array) for class 1 (Dropout)."""
    if isinstance(shap_values, list):
        return np.asarray(shap_values[1])
    arr = np.asarray(shap_values)
    if arr.ndim == 3:
        return arr[:, :, 1]
    return arr


def get_shap_values_for_pipeline(pipe, X_df: pd.DataFrame):
    """Unwrap ImbPipeline (scaler -> smote -> clf) and compute SHAP values for class 1 (Dropout)."""
    scaler = pipe.named_steps["scaler"]
    clf = pipe.named_steps["clf"]

    X_scaled = pd.DataFrame(
        scaler.transform(X_df),
        columns=X_df.columns,
        index=X_df.index,
    )
    explainer = shap.TreeExplainer(clf)
    raw_shap = explainer.shap_values(X_scaled)
    shap_pos = _extract_positive_shap(raw_shap)

    expected = explainer.expected_value
    if isinstance(expected, (list, np.ndarray)):
        base_val = float(np.asarray(expected).ravel()[-1])
    else:
        base_val = float(expected)

    return shap_pos, base_val, X_scaled


def encode_batch_df(raw_df: pd.DataFrame, feature_names: list[str]) -> pd.DataFrame:
    """Encode a raw UMPSA student CSV to match data_pipeline.py & train_tree_models.py."""
    df = raw_df.copy()

    # Check required raw columns
    required_raw = [
        c for c in feature_names if not c.startswith("Parents_Marital_Status_")
    ] + ["Parents_Marital_Status"]
    missing = [c for c in required_raw if c not in df.columns]
    if missing:
        raise ValueError(f"Uploaded CSV is missing required columns: {', '.join(missing)}")

    # Apply ordinal encodings if columns are strings
    for col, mapping in ENCODINGS.items():
        if col in df.columns and not pd.api.types.is_numeric_dtype(df[col]):
            df[col] = df[col].astype(str).str.strip().map(mapping)

    # One-hot encode Parents_Marital_Status consistently
    parents_series = df["Parents_Marital_Status"].astype(str).str.strip()
    for cat in PARENTS_CATEGORIES:
        df[f"Parents_Marital_Status_{cat}"] = (parents_series == cat).astype(int)

    X = df[feature_names].copy()
    if X.isna().any().any():
        bad_cols = X.columns[X.isna().any()].tolist()
        raise ValueError(
            f"Invalid or missing values detected after encoding in columns: {', '.join(bad_cols)}. "
            "Please check spelling (e.g., Green/Yellow/Red, Paid/Overdue, B40/M40/T20)."
        )
    return X


def classify_risk(prob: float, low_upper: float = DEFAULT_LOW_UPPER, high_lower: float = DEFAULT_HIGH_LOWER) -> str:
    if prob < low_upper:
        return "Low"
    if prob < high_lower:
        return "Moderate"
    return "High"


def score_batch_dataframe(raw_df: pd.DataFrame, model_key: str = "model_a") -> tuple[pd.DataFrame, pd.DataFrame]:
    """Score an uploaded cohort CSV and return (scored_df, encoded_X)."""
    pipe, metadata = load_model_and_meta(model_key)
    feature_names = metadata["models"][model_key]["feature_names"]
    low_upper = metadata.get("risk_cutoffs", {}).get("low_upper", DEFAULT_LOW_UPPER)
    high_lower = metadata.get("risk_cutoffs", {}).get("high_lower", DEFAULT_HIGH_LOWER)

    X = encode_batch_df(raw_df, feature_names)
    probs = pipe.predict_proba(X)[:, 1]

    out = raw_df.copy()
    if "Student_ID" not in out.columns:
        out.insert(0, "Student_ID", [f"STU{i+1:03d}" for i in range(len(out))])

    out["Dropout_Probability"] = np.round(probs, 4)
    out["Dropout_Risk_%"] = np.round(probs * 100, 1)
    out["Risk_Band"] = [classify_risk(p, low_upper, high_lower) for p in probs]
    out["Predicted_Outcome"] = np.where(probs >= 0.50, "Dropout", "Graduate")

    # Quick advisor priority tag
    out["Recommended_Action"] = np.where(
        out["Risk_Band"] == "High",
        "Urgent 1-on-1 PA Meeting (Within 1 Week)",
        np.where(
            out["Risk_Band"] == "Moderate",
            "Proactive Check-in (Within 2-3 Weeks)",
            "Routine Semester Advising",
        ),
    )
    return out, X


def compute_local_shap(model_key: str, X_encoded: pd.DataFrame, row_idx: int) -> pd.DataFrame:
    """Return sorted per-feature SHAP contributions for a single student row."""
    pipe, _ = load_model_and_meta(model_key)
    row_df = X_encoded.iloc[[row_idx]]
    shap_pos, _, _ = get_shap_values_for_pipeline(pipe, row_df)
    vals = shap_pos[0]

    contrib = pd.DataFrame({
        "Feature": [READABLE_LABELS.get(c, c) for c in X_encoded.columns],
        "SHAP_Impact": vals,
        "Abs_Impact": np.abs(vals),
    }).sort_values("Abs_Impact", ascending=False)
    return contrib


def generate_global_shap_assets():
    """Generate and save global SHAP summary & bar plots for Model A and Model B."""
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    with open(SPLITS_PATH, "rb") as f:
        splits = pickle.load(f)

    for model_key, split_key, suffix in [
        ("model_a", "full", "a"),
        ("model_b", "early", "b"),
    ]:
        pipe, metadata = load_model_and_meta(model_key)
        feature_names = metadata["models"][model_key]["feature_names"]
        _, X_test_full = splits[split_key]
        X_test = X_test_full[feature_names]

        shap_pos, _, _ = get_shap_values_for_pipeline(pipe, X_test)
        display_names = [READABLE_LABELS.get(c, c) for c in feature_names]

        # 1. Global SHAP Beeswarm Plot
        plt.figure(figsize=(9, 5.5))
        shap.summary_plot(
            shap_pos,
            X_test,
            feature_names=display_names,
            show=False,
            plot_size=(9, 5.5),
        )
        plt.title(
            f"Global SHAP Risk Drivers — {metadata['models'][model_key]['label']}",
            fontsize=12,
            fontweight="bold",
            pad=12,
        )
        plt.tight_layout()
        plt.savefig(ASSETS_DIR / f"shap_summary_{suffix}.png", dpi=200, bbox_inches="tight")
        plt.close("all")

        # 2. Mean |SHAP| Importance Bar Plot
        mean_abs = np.abs(shap_pos).mean(axis=0)
        imp_df = pd.DataFrame({"Feature": display_names, "Mean_SHAP": mean_abs}).sort_values(
            "Mean_SHAP", ascending=True
        )
        plt.figure(figsize=(8.5, 5))
        plt.barh(imp_df["Feature"], imp_df["Mean_SHAP"], color="#2563EB")
        plt.xlabel("Mean |SHAP Value| (Impact on Dropout Risk)")
        plt.title(
            f"Top Feature Importance — {metadata['models'][model_key]['label']}",
            fontsize=12,
            fontweight="bold",
        )
        plt.grid(axis="x", linestyle="--", alpha=0.4)
        plt.tight_layout()
        plt.savefig(ASSETS_DIR / f"shap_bar_{suffix}.png", dpi=200, bbox_inches="tight")
        plt.close("all")
        print(f"Saved SHAP plots for {model_key} -> assets/shap_summary_{suffix}.png & shap_bar_{suffix}.png")


def generate_sample_batch_csv(n_students: int = 25):
    """Create a realistic 25-student sample CSV for Tab 4 live demo."""
    if not RAW_CSV_PATH.exists():
        print(f"Raw CSV not found at {RAW_CSV_PATH}; skipping sample batch generation.")
        return
    df = pd.read_csv(RAW_CSV_PATH)
    cols_to_keep = [
        "Student_ID",
        "Y1S1_GPA", "Y1S2_GPA", "Y2S3_GPA", "Y2S4_GPA", "Latest_CGPA",
        "Adab_Point_Status", "Cocurriculum_Module", "College_Fee_Status",
        "Family_Financial_Status", "Mental_Health_Status", "Parents_Marital_Status",
    ]
    sample = df[cols_to_keep].sample(n=min(n_students, len(df)), random_state=42).sort_values("Student_ID")
    sample.to_csv(SAMPLE_BATCH_PATH, index=False)
    print(f"Saved sample batch CSV ({len(sample)} students) -> {SAMPLE_BATCH_PATH}")


if __name__ == "__main__":
    generate_global_shap_assets()
    generate_sample_batch_csv(25)
    print("Module 4 SHAP & Batch assets ready!")
