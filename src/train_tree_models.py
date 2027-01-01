from pathlib import Path
import pickle
import numpy as np
from imblearn.over_sampling import SMOTE
from imblearn.pipeline import Pipeline as ImbPipeline
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    average_precision_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import GridSearchCV, StratifiedKFold
from sklearn.preprocessing import StandardScaler
from xgboost import XGBClassifier

# Works whether executed from project root or inside src/
BASE_DIR = Path(__file__).resolve().parent.parent
SPLITS_PATH = BASE_DIR / "data" / "processed_splits.pkl"
MODELS_DIR = BASE_DIR / "models"
RANDOM_STATE = 42

# Risk band cut-offs for predicted Dropout probability
RISK_CUTOFFS = {"low_upper": 0.30, "high_lower": 0.70}

# Form-aligned subsets of your untouched data/processed_splits.pkl
MODEL_A_COLS = [
    "Y1S1_GPA",
    "Y1S2_GPA",
    "Y2S3_GPA",
    "Y2S4_GPA",
    "Adab_Point_Status",
    "Cocurriculum_Module",
    "College_Fee_Status",
    "Family_Financial_Status",
    "Mental_Health_Status",
    "Parents_Marital_Status_Divorced",
    "Parents_Marital_Status_Married",
    "Parents_Marital_Status_Separated",
    "Parents_Marital_Status_Widowed",
]

MODEL_B_COLS = [c for c in MODEL_A_COLS if c not in ("Y2S3_GPA", "Y2S4_GPA")]

MODEL_SPECS = {
    "model_a": {
        "label": "Model A (Full: Year 1 + Year 2)",
        "split_key": "full",
        "cols": MODEL_A_COLS,
        "pkl_file": MODELS_DIR / "model_a_best.pkl",
    },
    "model_b": {
        "label": "Model B (Early Warning: Year 1 Only)",
        "split_key": "early",
        "cols": MODEL_B_COLS,
        "pkl_file": MODELS_DIR / "model_b_best.pkl",
    },
}


def get_candidates() -> dict:
    # Keep n_jobs=1 inside estimators so GridSearchCV(n_jobs=-1) avoids
    # thread oversubscription on Windows.
    return {
        "Random Forest": {
            "estimator": RandomForestClassifier(random_state=RANDOM_STATE, n_jobs=1),
            "param_grid": {
                "smote__k_neighbors": [3, 5],
                "clf__n_estimators": [150, 300],
                "clf__max_depth": [None, 6, 12],
                "clf__min_samples_split": [2, 5],
                "clf__min_samples_leaf": [1, 2],
            },
        },
        "XGBoost": {
            "estimator": XGBClassifier(
                random_state=RANDOM_STATE,
                eval_metric="logloss",
                scale_pos_weight=1,  # SMOTE already balances each training fold
                n_jobs=1,
            ),
            "param_grid": {
                "smote__k_neighbors": [3, 5],
                "clf__n_estimators": [100, 200],
                "clf__max_depth": [3, 5],
                "clf__learning_rate": [0.05, 0.1],
                "clf__subsample": [0.8, 1.0],
                "clf__colsample_bytree": [0.8, 1.0],
            },
        },
    }


def evaluate_model(model, X_test, y_test) -> dict:
    y_pred = model.predict(X_test)
    y_prob = model.predict_proba(X_test)[:, 1]
    return {
        "f1_dropout": round(float(f1_score(y_test, y_pred, pos_label=1)), 4),
        "precision_dropout": round(float(precision_score(y_test, y_pred, pos_label=1)), 4),
        "recall_dropout": round(float(recall_score(y_test, y_pred, pos_label=1)), 4),
        "roc_auc": round(float(roc_auc_score(y_test, y_prob)), 4),
        "pr_auc": round(float(average_precision_score(y_test, y_prob)), 4),
        "confusion_matrix": confusion_matrix(y_test, y_pred).tolist(),
    }


def main():
    if not SPLITS_PATH.exists():
        raise FileNotFoundError(
            f"{SPLITS_PATH} not found. Run `python src/data_pipeline.py` first."
        )

    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    with open(SPLITS_PATH, "rb") as f:
        splits = pickle.load(f)

    y_train = splits["y_train"]
    y_test = splits["y_test"]
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)

    metadata = {
        "positive_label": "Dropout (1)",
        "train_size": int(len(y_train)),
        "test_size": int(len(y_test)),
        "risk_cutoffs": RISK_CUTOFFS,
        "models": {},
    }

    for key, spec in MODEL_SPECS.items():
        print(f"\n{'=' * 68}\nTraining {spec['label']} ({len(spec['cols'])} features)\n{'=' * 68}")
        X_train_full, X_test_full = splits[spec["split_key"]]
        X_train = X_train_full[spec["cols"]]
        X_test = X_test_full[spec["cols"]]

        comparison = {}
        best_algo = None
        best_cv_f1 = -1.0
        best_estimator = None

        for algo_name, cfg in get_candidates().items():
            # StandardScaler + SMOTE strictly inside ImbPipeline: no leakage into CV folds
            pipe = ImbPipeline(
                steps=[
                    ("scaler", StandardScaler()),
                    ("smote", SMOTE(random_state=RANDOM_STATE)),
                    ("clf", cfg["estimator"]),
                ]
            )

            grid = GridSearchCV(
                estimator=pipe,
                param_grid=cfg["param_grid"],
                scoring="f1",  # F1 for pos_label=1 (Dropout)
                cv=cv,
                n_jobs=-1,
                refit=True,
            )
            grid.fit(X_train, y_train)
            holdout = evaluate_model(grid.best_estimator_, X_test, y_test)

            comparison[algo_name] = {
                "cv_f1_dropout": round(float(grid.best_score_), 4),
                "best_params": grid.best_params_,
                "holdout_metrics": holdout,
            }
            print(
                f"{algo_name:14s} | CV F1={grid.best_score_:.4f} | "
                f"Test F1={holdout['f1_dropout']:.4f} | "
                f"Precision={holdout['precision_dropout']:.4f} | "
                f"Recall={holdout['recall_dropout']:.4f} | "
                f"ROC-AUC={holdout['roc_auc']:.4f} | "
                f"PR-AUC={holdout['pr_auc']:.4f}"
            )
            print(f"  Best params: {grid.best_params_}")
            print(f"  Confusion matrix [[TN, FP], [FN, TP]]: {holdout['confusion_matrix']}")

            # Select best by 5-fold CV F1 (tie-break by holdout ROC-AUC)
            if (grid.best_score_ > best_cv_f1) or (
                np.isclose(grid.best_score_, best_cv_f1)
                and holdout["roc_auc"] > comparison[best_algo]["holdout_metrics"]["roc_auc"]
            ):
                best_cv_f1 = float(grid.best_score_)
                best_algo = algo_name
                best_estimator = grid.best_estimator_

        # Standard pickle so both pickle.load() and joblib.load() can read it
        with open(spec["pkl_file"], "wb") as f:
            pickle.dump(best_estimator, f)
        print(f"--> Saved winner for {key}: {best_algo} -> {spec['pkl_file']}")

        metadata["models"][key] = {
            "label": spec["label"],
            "winner": best_algo,
            "pkl_file": str(spec["pkl_file"].relative_to(BASE_DIR)),
            "feature_names": spec["cols"],
            "comparison": comparison,
        }

    meta_path = MODELS_DIR / "model_metadata.pkl"
    with open(meta_path, "wb") as f:
        pickle.dump(metadata, f)
    print(f"\nSaved metadata -> {meta_path}")


if __name__ == "__main__":
    main()