import os
import pickle
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split

FILE = "data/Student Academic Performance .csv"
GRADES = {"A": 4.0, "A-": 3.67, "B+": 3.33, "B": 3.0, "B-": 2.67, "C+": 2.33,
          "C": 2.0, "C-": 1.67, "D+": 1.33, "D": 1.0, "F": 0.0}

# 1. Load the data
df = pd.read_csv(FILE)
print("Shape:", df.shape)
print("Missing values:", df.isna().sum().sum())
print("Duplicates:", df.duplicated().sum())
print(df["Target"].value_counts())

# 2. EDA charts
os.makedirs("assets", exist_ok=True)

def save_chart(name, title):
    plt.title(title)
    plt.tight_layout()
    plt.savefig(f"assets/{name}.png", dpi=200)
    plt.close()

df["Target"].value_counts().plot(kind="bar", rot=0)
save_chart("target_count", "Graduate vs Dropout")

df.boxplot(column="Latest_CGPA", by="Target")
plt.suptitle("")
save_chart("cgpa_by_target", "CGPA by Target")

for col in ["College_Fee_Status", "Mental_Health_Status", "Adab_Point_Status"]:
    rate = df.groupby(col)["Target"].apply(lambda x: (x == "Dropout").mean() * 100)
    rate.plot(kind="bar", rot=0, ylabel="Dropout rate (%)")
    save_chart(f"dropout_by_{col}", f"Dropout rate by {col}")

gpa_cols = ["Y1S1_GPA", "Y1S2_GPA", "Y2S3_GPA", "Y2S4_GPA"]
df.groupby("Target")[gpa_cols].mean().T.plot(marker="o", ylabel="Average GPA")
save_chart("gpa_trend", "GPA trend by Target")

# 3. Turn text into numbers
data = df.copy()
subjects = [c for c in data.columns[1:26] if not c.endswith("_GPA")]
for col in subjects:
    data[col] = data[col].map(GRADES)

data["Adab_Point_Status"] = data["Adab_Point_Status"].map({"Green": 0, "Yellow": 1, "Red": 2})
data["Mental_Health_Status"] = data["Mental_Health_Status"].map({"Good": 0, "Moderate": 1, "Poor": 2})
data["Family_Financial_Status"] = data["Family_Financial_Status"].map({"B40": 0, "M40": 1, "T20": 2})
data["Cocurriculum_Module"] = data["Cocurriculum_Module"].map({"Not Completed": 0, "Completed": 1})
data["College_Fee_Status"] = data["College_Fee_Status"].map({"Paid": 0, "Overdue": 1})
data = pd.get_dummies(data, columns=["Parents_Marital_Status"], dtype=int)

y = data["Target"].map({"Graduate": 0, "Dropout": 1})
X = data.drop(columns=["Student_ID", "Target", "Gender", "Academic_Standing"])

# 4. Same train/test students for everyone
train_id, test_id = train_test_split(df.index, test_size=0.2, stratify=y, random_state=42)

# Model B (early warning): Year 1 results + profile only
year2_start = list(df.columns).index("Differential Equation")
year2_cols = list(df.columns[year2_start:list(df.columns).index("Latest_CGPA") + 1])
X_early = X.drop(columns=year2_cols)

splits = {
    "full": (X.loc[train_id], X.loc[test_id]),
    "early": (X_early.loc[train_id], X_early.loc[test_id]),
    "y_train": y.loc[train_id],
    "y_test": y.loc[test_id],
    "test_info": df.loc[test_id, ["Gender", "Family_Financial_Status"]],
}

with open("data/processed_splits.pkl", "wb") as f:
    pickle.dump(splits, f)

print("Full features:", X.shape[1], "| Early features:", X_early.shape[1])
print("Train:", len(train_id), "| Test:", len(test_id))
print("Missing after encoding:", X.isna().sum().sum())
print("Early columns:", list(X_early.columns))