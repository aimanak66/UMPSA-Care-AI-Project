import pickle
from pathlib import Path
import pandas as pd
import streamlit as st

BASE_DIR = Path(__file__).resolve().parent.parent
METRICS = ["Accuracy", "Precision", "Recall", "F1", "ROC-AUC", "CV F1 mean", "CV F1 std"]


def render_tab3():
    st.header("Model Comparison")
    st.caption("Synthetic data with a formula-based label. Test set: 100 students.")
    with open(BASE_DIR / "models/comparison_results.pkl", "rb") as f:
        results = pickle.load(f)

    choice = st.radio("Version", ["Model A", "Model B"], horizontal=True, key="t3_version",
                      help="A = Year 1 + Year 2. B = early warning, Year 1 only.")
    data = results[choice]
    table = pd.DataFrame({m: {k: r[k] for k in METRICS} for m, r in data.items()}).T
    st.dataframe(table.style.format("{:.3f}"))

    model = st.selectbox("Confusion matrix for", list(data), key="t3_model")
    st.table(pd.DataFrame(data[model]["cm"],
                          index=["Actual Graduate", "Actual Dropout"],
                          columns=["Predicted Graduate", "Predicted Dropout"]))

    st.subheader("ROC curves")
    st.image(str(BASE_DIR / f"assets/roc_{choice[-1].lower()}.png"))


if __name__ == "__main__":
    render_tab3()