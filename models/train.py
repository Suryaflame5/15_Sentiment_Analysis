import os
import sys
import json
import pandas as pd
import joblib
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.svm import LinearSVC
from sklearn.model_selection import GridSearchCV, train_test_split
from shared.ml.metrics import calculate_classification_metrics

def train_nlp_model():
    train_path = "datasets/train.csv"
    if not os.path.exists(train_path):
        raise FileNotFoundError("Missing datasets/train.csv. Run generate_data.py first.")
        
    df = pd.read_csv(train_path).dropna()
    
    text_col = "Text" if "Text" in df.columns else ("EmailBody" if "EmailBody" in df.columns else ("ResumeText" if "ResumeText" in df.columns else "ReviewText"))
    target_col = "Sentiment"
    
    X = df[text_col]
    y = df[target_col]
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    pipeline = Pipeline([
        ('tfidf', TfidfVectorizer(max_features=1000, ngram_range=(1, 2))),
        ('estimator', LinearSVC(random_state=42))
    ])
    
    raw_grid = {"C": [0.1, 1.0]}
    param_grid = {f"estimator__{k}": v for k, v in raw_grid.items()}
    
    grid = GridSearchCV(pipeline, param_grid, cv=3, scoring='f1_macro', n_jobs=-1)
    grid.fit(X_train, y_train)
    
    best_pipeline = grid.best_estimator_
    
    y_pred = best_pipeline.predict(X_test)
    try:
        y_prob = best_pipeline.predict_proba(X_test)
    except AttributeError:
        y_prob = None
        
    metrics = calculate_classification_metrics(y_test, y_pred, y_prob)
    metrics["best_params"] = {k.replace("estimator__", ""): v for k, v in grid.best_params_.items()}
    
    os.makedirs("saved_models", exist_ok=True)
    joblib.dump(best_pipeline, "saved_models/model.joblib")
    
    with open("saved_models/metrics.json", "w") as f:
        json.dump(metrics, f, indent=4)
        
    print("NLP Model trained & saved!")

if __name__ == "__main__":
    train_nlp_model()
