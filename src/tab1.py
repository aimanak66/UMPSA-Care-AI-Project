import pandas as pd
import streamlit as st

FILE = "data/student_data.xlsx"


@st.cache_data
def load_data():
    with pd.ExcelFile(FILE) as xl:
        df = xl.parse("Student Dataset")
        dict_sheets = [s for s in xl.sheet_names if "dict" in s.lower()]
        if not dict_sheets:
            dict_sheets = [s for s in xl.sheet_names if s != "Student Dataset"]
        dict_df = xl.parse(dict_sheets[0]).dropna(how="all") if dict_sheets else None
    return df, dict_df


def render_tab1(section: str = "All"):
    df, dict_df = load_data()

    if section in ("All", "Student Data Explorer"):
        st.header("Student Data Explorer")
        st.caption("Note: this dataset is synthetic (not real student records).")

        f1, f2, f3, f4 = st.columns(4)
        target = f1.selectbox("Target", ["All"] + sorted(df["Target"].dropna().unique().tolist()), key="tab1_target")
        fee = f2.selectbox("College Fee Status", ["All"] + sorted(df["College_Fee_Status"].dropna().unique().tolist()), key="tab1_fee")
        mental = f3.selectbox("Mental Health Status", ["All"] + sorted(df["Mental_Health_Status"].dropna().unique().tolist()), key="tab1_mental")
        adab = f4.selectbox("Adab Point Status", ["All"] + sorted(df["Adab_Point_Status"].dropna().unique().tolist()), key="tab1_adab")

        view = df.copy()
        if target != "All":
            view = view[view["Target"] == target]
        if fee != "All":
            view = view[view["College_Fee_Status"] == fee]
        if mental != "All":
            view = view[view["Mental_Health_Status"] == mental]
        if adab != "All":
            view = view[view["Adab_Point_Status"] == adab]

        a, b, c = st.columns(3)
        a.metric("Students", len(view))
        avg_cgpa = f"{view['Latest_CGPA'].mean():.2f}" if len(view) > 0 else "N/A"
        b.metric("Average CGPA", avg_cgpa)
        c.metric("Dropout rate (all students)", f"{(df['Target'] == 'Dropout').mean():.1%}")

        if len(view) == 0:
            st.warning("No students match the selected filters.")
        else:
            st.dataframe(view, use_container_width=True)

    if section in ("All", "EDA Charts (All Students)"):
        st.header("EDA Charts (All Students)")
        charts = [
            "target_count",
            "cgpa_by_target",
            "gpa_trend",
            "dropout_by_College_Fee_Status",
            "dropout_by_Mental_Health_Status",
            "dropout_by_Adab_Point_Status",
        ]
        left, right = st.columns(2)
        for i, name in enumerate(charts):
            column = left if i % 2 == 0 else right
            column.image(f"assets/{name}.png")

    if section in ("All", "Data Dictionary"):
        st.header("Data Dictionary")
        if dict_df is not None:
            st.dataframe(dict_df, use_container_width=True, hide_index=True)
        else:
            st.info("Data dictionary sheet was not found in student_data.xlsx.")


if __name__ == "__main__":
    render_tab1()