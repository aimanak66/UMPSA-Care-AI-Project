# 🎓 UMPSA-Care: AI Student Academic Performance & Dropout Risk Prediction System

**Course:** BSD3513 Introduction to Artificial Intelligence (Group Project — Group H)  
**Institution:** Universiti Malaysia Pahang Al-Sultan Abdullah (UMPSA) • Pusat Sains Matematik  
**Live Web App:** https://umpsa-care-ai-project.streamlit.app

---

## 📌 Project Overview
**UMPSA-Care** is an interactive, explainable AI decision-support system designed for *Penasihat Akademik* (Academic Advisors) to identify at-risk students early and recommend targeted interventions.

### Dual-Model Architecture
- **Model A (Full Track):** Uses Year 1 + Year 2 semester GPAs and non-academic student profile features.
- **Model B (Early Warning Track):** Uses Year 1 semester GPAs + profile features only, enabling proactive intervention before Year 2.

---

## ✨ Key Features (4-Tab Streamlit Application)
1. **📊 Tab 1 — Data & Cohort Explorer (`src/tab1.py`):** Interactive filtering, KPI summary cards, EDA visualizations, and Data Dictionary.
2. **🎯 Tab 2 — Single-Student Predictor (`src/tab2.py`):** Real-time risk scoring (Low / Moderate / High) with tailored *Penasihat Akademik* intervention advice.
3. **🏆 Tab 3 — AI Model Benchmark (`src/tab3.py`):** Side-by-side comparison of **Random Forest**, **XGBoost**, and **Neural Network (MLP)** across Accuracy, Precision, Recall, F1, ROC-AUC, and Confusion Matrices.
4. **🔍 Tab 4 — SHAP XAI & Batch Screener (`src/tab4.py`):** Global SHAP risk driver plots, cohort CSV upload/scoring, risk-band filtering, downloadable flagged student list, and per-student local SHAP explanations.

---

## 🗂️ Repository Structure
```text
UMPSA-Care-AI-Project/
├── app.py                        # Main Streamlit application (4-tab integration)
├── requirements.txt              # Python dependencies for Streamlit Cloud
├── README.md                     # Documentation & deployment guide
├── src/
│   ├── data_pipeline.py          # Data cleaning, encoding, EDA charts & splits (Vasanth)
│   ├── train_tree_models.py      # SMOTE + GridSearchCV for RF & XGBoost (Sabrina)
│   ├── train_neural_net.py       # MLP Neural Network & unified benchmarks (Syamimie)
│   ├── explainability_batch.py   # SHAP TreeExplainer & Batch CSV engine (Aiman)
│   ├── tab1.py                   # Tab 1 UI (Vasanth)
│   ├── tab2.py                   # Tab 2 UI (Sabrina)
│   ├── tab3.py                   # Tab 3 UI (Syamimie)
│   └── tab4.py                   # Tab 4 UI (Aiman)
├── data/                         # Dataset, processed_splits.pkl & sample_umpsa_batch.csv
├── models/                       # Saved pipelines (model_a_best.pkl, model_b_best.pkl, mlp_*.pkl)
└── assets/                       # High-res EDA, ROC, Confusion Matrix & SHAP figures
```

---

## 🚀 Run Locally
```bash
git clone https://github.com/aimanak66/UMPSA-Care-AI-Project.git
cd UMPSA-Care-AI-Project
pip install -r requirements.txt
streamlit run app.py
```

---

## 👥 Group H Members (Equal 25% Share)
| Name | Matric ID | Module Ownership |
|:---|:---|:---|
| Vasanth Kumar Batumalai | SD24080 | Data Pipeline, EDA & Tab 1 |
| Siti Nur Sabrina Binti Mat Hassan | SD24016 | Tree Models (RF/XGBoost) & Tab 2 |
| Wan Nurul Syamimie Binti Wan Aziz | SD24021 | Neural Network (MLP), Benchmarks & Tab 3 |
| Muhamad Aiman Bin Ahmad Karsani | SD24009 | SHAP XAI, Batch CSV, Tab 4 & Cloud Deploy |
