
import pandas as pd
import joblib

from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)

# Define project paths
BASE_DIR = Path(__file__).resolve().parents[2]

DATA_PATH = BASE_DIR / "data" / "training_examples.csv"
MODEL_DIR = BASE_DIR / "backend" / "models"
MODEL_PATH = MODEL_DIR / "somamind_classifier.joblib"

# Create models folder if it does not exist
MODEL_DIR.mkdir(parents=True, exist_ok=True)

# Load dataset
print("Loading dataset...")

df = pd.read_csv(DATA_PATH)

# Clean dataset
df = df.dropna(subset=["text", "label"])
df["text"] = df["text"].astype(str).str.strip()
df["label"] = df["label"].astype(str).str.strip()

df = df[df["text"] != ""]
df = df.drop_duplicates(subset=["text"])

X = df["text"]
y = df["label"]

print(f"Total examples: {len(df)}")
print("\nCategory distribution:")
print(y.value_counts())

# Split dataset into training and testing sets
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

print(f"\nTraining examples: {len(X_train)}")
print(f"Testing examples: {len(X_test)}")

# Build machine learning pipeline
model = Pipeline([
    (
        "tfidf",
        TfidfVectorizer(ngram_range=(1, 2))
    ),
    (
        "classifier",
        LogisticRegression(max_iter=1000)
    )
])

# Train model
print("\nTraining model...")

model.fit(X_train, y_train)

# Predict test examples
y_pred = model.predict(X_test)

# Evaluate model
print("\nModel Evaluation")
print("----------------")

print(f"Accuracy: {accuracy_score(y_test, y_pred):.2%}")

print("\nClassification Report:")
print(classification_report(y_test, y_pred, zero_division=0))

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, y_pred))


cm = confusion_matrix(y_test, y_pred, labels=model.classes_)

print("\nConfusion Matrix with Category Names:")
print(pd.DataFrame(
    cm,
    index=model.classes_,
    columns=model.classes_
).to_string())

# Save trained model
joblib.dump(model, MODEL_PATH)

print(f"\nModel saved successfully: {MODEL_PATH}")
