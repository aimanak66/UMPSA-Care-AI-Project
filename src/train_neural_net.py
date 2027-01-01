import pickle
import matplotlib.pyplot as plt
from imblearn.over_sampling import SMOTE
from imblearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (ConfusionMatrixDisplay, accuracy_score, confusion_matrix,
                             f1_score, precision_score, recall_score, roc_auc_score, roc_curve)
from sklearn.model_selection import GridSearchCV, StratifiedKFold, cross_val_score
from sklearn.neural_network import MLPClassifier
from sklearn.preprocessing import StandardScaler

# Same columns as Vasanth's tree models, so the comparison is fair
from train_tree_models import BASE_DIR, MODEL_A_COLS, MODEL_B_COLS


def make_pipeline(model):
    return Pipeline([("scaler", StandardScaler()),
                     ("smote", SMOTE(random_state=42)),
                     ("clf", model)])


def load(path):
    with open(BASE_DIR / path, "rb") as f:
        return pickle.load(f)


splits = load("data/processed_splits.pkl")
y_train, y_test = splits["y_train"], splits["y_test"]
cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
(BASE_DIR / "assets").mkdir(exist_ok=True)
results = {}

for name, split, cols, tree_file in [
        ("Model A", "full", MODEL_A_COLS, "models/model_a_best.pkl"),
        ("Model B", "early", MODEL_B_COLS, "models/model_b_best.pkl")]:
    X_train, X_test = splits[split][0][cols], splits[split][1][cols]

    # 1. Tune the neural network
    grid = GridSearchCV(
        make_pipeline(MLPClassifier(max_iter=2000, random_state=42)),
        {"clf__hidden_layer_sizes": [(16,), (32,), (32, 16)],
         "clf__alpha": [0.001, 0.01, 0.1],
         "clf__learning_rate_init": [0.001, 0.01]},
        scoring="f1", cv=cv, n_jobs=-1)
    grid.fit(X_train, y_train)
    mlp = grid.best_estimator_
    with open(BASE_DIR / f"models/mlp_{name[-1].lower()}.pkl", "wb") as f:
        pickle.dump(mlp, f)
    print(f"\n{name} best MLP settings: {grid.best_params_}")

    # 2. Compare 4 models on the same data
    tree = load(tree_file)
    tree_name = load("models/model_metadata.pkl")["models"][f"model_{name[-1].lower()}"]["winner"]
    logistic = make_pipeline(LogisticRegression()).fit(X_train, y_train)
    # Random Forest: rebuild Vasanth's best settings
    from sklearn.ensemble import RandomForestClassifier
    info = load("models/model_metadata.pkl")["models"][f"model_{name[-1].lower()}"]
    forest = make_pipeline(RandomForestClassifier(random_state=42))
    forest.set_params(**info["comparison"]["Random Forest"]["best_params"]).fit(X_train, y_train)

    models = {"Logistic Regression (baseline)": logistic, "Random Forest": forest,
              "Neural Network (MLP)": mlp}
    if tree_name == "XGBoost":
        models["XGBoost"] = tree

    results[name] = {}
    for model_name, model in models.items():
        pred = model.predict(X_test)
        prob = model.predict_proba(X_test)[:, 1]
        scores = cross_val_score(model, X_train, y_train, cv=cv, scoring="f1")
        fpr, tpr, _ = roc_curve(y_test, prob)
        results[name][model_name] = {
            "Accuracy": accuracy_score(y_test, pred),
            "Precision": precision_score(y_test, pred),
            "Recall": recall_score(y_test, pred),
            "F1": f1_score(y_test, pred),
            "ROC-AUC": roc_auc_score(y_test, prob),
            "CV F1 mean": scores.mean(),
            "CV F1 std": scores.std(),
            "cm": confusion_matrix(y_test, pred),
            "fpr": fpr, "tpr": tpr}
        r = results[name][model_name]
        print(f"{model_name:32s} Acc={r['Accuracy']:.3f} Prec={r['Precision']:.3f} "
              f"Rec={r['Recall']:.3f} F1={r['F1']:.3f} AUC={r['ROC-AUC']:.3f} "
              f"CV={r['CV F1 mean']:.3f}+/-{r['CV F1 std']:.3f}")

    # 3. Save charts for the report
    tag = name[-1].lower()
    fig, axes = plt.subplots(1, len(models), figsize=(4 * len(models), 3.5))
    for ax, (model_name, r) in zip(axes, results[name].items()):
        ConfusionMatrixDisplay(r["cm"], display_labels=["Graduate", "Dropout"]).plot(ax=ax, colorbar=False)
        ax.set_title(model_name, fontsize=10)
    plt.tight_layout()
    plt.savefig(BASE_DIR / f"assets/confusion_{tag}.png", dpi=200)
    plt.close()

    for model_name, r in results[name].items():
        plt.plot(r["fpr"], r["tpr"], label=f"{model_name} ({r['ROC-AUC']:.3f})")
    plt.plot([0, 1], [0, 1], "k--")
    plt.xlabel("False Positive Rate")
    plt.ylabel("True Positive Rate")
    plt.title(f"ROC curve - {name}")
    plt.legend(fontsize=8)
    plt.tight_layout()
    plt.savefig(BASE_DIR / f"assets/roc_{tag}.png", dpi=200)
    plt.close()

with open(BASE_DIR / "models/comparison_results.pkl", "wb") as f:
    pickle.dump(results, f)
print("\nDone. Saved models and charts.")