from sklearn.tree import DecisionTreeClassifier
import pandas as pd
import joblib

# ---------------- DATASET ----------------
data = [
    [30, 90, 9, "GOOD"],
    [28, 85, 8, "GOOD"],
    [26, 80, 7, "GOOD"],
    [24, 75, 7, "GOOD"],
    [22, 70, 6, "AVERAGE"],
    [20, 65, 6, "AVERAGE"],
    [18, 60, 5, "AVERAGE"],
    [16, 55, 5, "AVERAGE"],
    [14, 50, 4, "RISK"],
    [12, 45, 3, "RISK"],

    [31, 92, 9, "GOOD"],
    [29, 88, 8, "GOOD"],
    [27, 83, 8, "GOOD"],
    [25, 78, 7, "GOOD"],
    [23, 72, 6, "AVERAGE"],
    [21, 68, 6, "AVERAGE"],
    [19, 63, 5, "AVERAGE"],
    [17, 58, 5, "AVERAGE"],
    [15, 52, 4, "RISK"],
    [13, 48, 3, "RISK"],

    [32, 94, 10, "GOOD"],
    [30, 90, 9, "GOOD"],
    [28, 86, 8, "GOOD"],
    [26, 82, 7, "GOOD"],
    [24, 76, 7, "GOOD"],
    [22, 71, 6, "AVERAGE"],
    [20, 66, 6, "AVERAGE"],
    [18, 61, 5, "AVERAGE"],
    [16, 56, 5, "AVERAGE"],
    [14, 51, 4, "RISK"],

    [33, 96, 10, "GOOD"],
    [31, 91, 9, "GOOD"],
    [29, 87, 8, "GOOD"],
    [27, 84, 8, "GOOD"],
    [25, 79, 7, "GOOD"],
    [23, 73, 6, "AVERAGE"],
    [21, 69, 6, "AVERAGE"],
    [19, 64, 5, "AVERAGE"],
    [17, 59, 5, "AVERAGE"],
    [15, 54, 4, "RISK"]
]

# Convert to DataFrame
df = pd.DataFrame(data, columns=["internal_avg", "attendance", "assignment", "label"])

# ---------------- FEATURES ----------------
X = df[["internal_avg", "attendance", "assignment"]]
y = df["label"]

# ---------------- MODEL ----------------
model = DecisionTreeClassifier(
    max_depth=5,          # prevents overfitting
    random_state=42
)

model.fit(X, y)

# ---------------- SAVE ----------------
joblib.dump(model, "model.pkl")

print("🔥 Upgraded Model Trained Successfully!")