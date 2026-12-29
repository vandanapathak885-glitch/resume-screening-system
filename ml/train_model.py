import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline

data = pd.read_csv("ml/resumes.csv").dropna()
X_train, X_test, y_train, y_test = train_test_split(
    data["resume_text"], data["category"],
    test_size=0.2, stratify=data["category"], random_state=42)

model = make_pipeline(
    TfidfVectorizer(stop_words="english", max_features=5000),
    LogisticRegression(max_iter=1000, class_weight="balanced"))
model.fit(X_train, y_train)

print(classification_report(y_test, model.predict(X_test), zero_division=0))
joblib.dump(model, "ml/model.joblib")