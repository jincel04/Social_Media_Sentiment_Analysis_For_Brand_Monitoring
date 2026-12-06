from __future__ import annotations
import json, shutil, time
from datetime import datetime, timezone
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score, precision_score, recall_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.svm import LinearSVC
from app.ml.preprocessing import clean_text
from app.services.dataset_service import get_state, load_dataset, save_state
from app.utils.config import MODELS_DIR, RANDOM_STATE, RUNTIME_DIR, VERSIONS_DIR

METRICS = RUNTIME_DIR / "metrics.json"; HISTORY = RUNTIME_DIR / "prediction_history.json"
def now() -> str: return datetime.now(timezone.utc).isoformat()
def metadata_path() -> Path: return MODELS_DIR / "model_metadata.json"
def metadata() -> dict:
    return json.loads(metadata_path().read_text()) if metadata_path().exists() else {"version": 0, "active_model": None}
def write_json(path: Path, data: dict | list) -> None: path.write_text(json.dumps(data, indent=2), encoding="utf-8")

def training_data() -> tuple[pd.Series, pd.Series, dict]:
    df = load_dataset(); state = get_state(); text_col, target_col = state.get("text_column"), state.get("target_column")
    if not text_col or not target_col or text_col not in df or target_col not in df: raise ValueError("Could not identify text and target columns. Upload a labeled CSV with recognizable column names.")
    work = df[[text_col, target_col]].dropna().drop_duplicates(); x = work[text_col].map(clean_text); y = work[target_col].astype(str).str.strip().str.lower()
    usable = x.str.len() > 0; x, y = x[usable], y[usable]
    if len(y) < 6 or y.nunique() < 2: raise ValueError("Dataset needs at least 6 usable rows across two or more classes.")
    return x, y, {"before_rows": len(df), "after_rows": len(x), "removed_rows": len(df)-len(x), "text_column": text_col, "target_column": target_col}

def preprocessing_status() -> dict:
    x, y, details = training_data(); details.update(vocabulary_preview="Vocabulary is fitted only during training to prevent leakage.", classes=sorted(y.unique().tolist()))
    return details

def train(selected: str = "both") -> dict:
    x, y, prep = training_data(); counts = y.value_counts(); stratify = y if counts.min() >= 2 else None
    x_train, x_test, y_train, y_test = train_test_split(x, y, test_size=0.33 if len(x) < 30 else 0.2, random_state=RANDOM_STATE, stratify=stratify)
    choices = {"logistic_regression": LogisticRegression(max_iter=1000, class_weight="balanced", random_state=RANDOM_STATE), "linear_svm": LinearSVC(class_weight="balanced", random_state=RANDOM_STATE)}
    names = list(choices) if selected in ("both", "train_both") else [selected]
    results = {}; version = int(metadata().get("version", 0)) + 1
    for name in names:
        if name not in choices: raise ValueError("Unknown model selection.")
        began = time.perf_counter(); pipeline = Pipeline([("tfidf", TfidfVectorizer(ngram_range=(1,2), min_df=1, sublinear_tf=True)), ("model", choices[name])]); pipeline.fit(x_train, y_train)
        pred = pipeline.predict(x_test); elapsed = round(time.perf_counter()-began, 3); labels = sorted(y.unique().tolist())
        report = classification_report(y_test, pred, labels=labels, output_dict=True, zero_division=0)
        negative_label = next((label for label in labels if "neg" in label), None)
        metrics = {"accuracy": round(float(accuracy_score(y_test,pred)),4), "macro_f1": round(float(f1_score(y_test,pred,average="macro",zero_division=0)),4), "precision": round(float(precision_score(y_test,pred,average="macro",zero_division=0)),4), "recall": round(float(recall_score(y_test,pred,average="macro",zero_division=0)),4), "negative_recall": round(float(report.get(negative_label,{}).get("recall",0)),4) if negative_label else None, "training_seconds": elapsed, "per_class": report, "labels": labels, "confusion_matrix": confusion_matrix(y_test,pred,labels=labels).tolist(), "errors": [{"text": str(text)[:300], "actual": str(actual), "prediction": str(guess), "correct": bool(actual==guess)} for text,actual,guess in zip(x_test,y_test,pred)]}
        model_file = MODELS_DIR / f"{name}_pipeline.joblib"; joblib.dump(pipeline, model_file)
        version_dir = VERSIONS_DIR / f"v{version}"; version_dir.mkdir(exist_ok=True); shutil.copy2(model_file, version_dir / model_file.name)
        results[name] = metrics
    best = max(results, key=lambda key: results[key]["macro_f1"])
    meta = {"version": version, "active_model": best, "active_path": str(MODELS_DIR / f"{best}_pipeline.joblib"), "trained_at": now(), "training_rows": len(x_train), "test_rows": len(x_test), "training_text_length": float(x_train.str.len().mean()), "mode": get_state()["mode"], "models": list(results)}
    write_json(metadata_path(), meta); write_json(METRICS, results); return {"status":"completed", "best_model":best, "metadata":meta, "results":results, "preprocessing":prep}

def evaluation() -> dict: return json.loads(METRICS.read_text()) if METRICS.exists() else {}
def active_pipeline():
    meta = metadata(); path = meta.get("active_path")
    if not path or not Path(path).exists(): raise ValueError("No trained model is available. Please run Experiment 5 first.")
    return joblib.load(path), meta
def predict(text: str) -> dict:
    if not text or not text.strip(): raise ValueError("Text cannot be empty.")
    pipe, meta = active_pipeline(); clean = clean_text(text); prediction = str(pipe.predict([clean])[0]); result = {"prediction": prediction, "model": meta["active_model"], "version": f"v{meta['version']}", "timestamp": now()}
    model = pipe.named_steps["model"]
    if hasattr(pipe, "predict_proba"): result["confidence"] = round(float(np.max(pipe.predict_proba([clean])[0])),4)
    elif hasattr(model,"decision_function"): result["score"] = round(float(np.max(model.decision_function(pipe.named_steps['tfidf'].transform([clean])))),4)
    history = json.loads(HISTORY.read_text()) if HISTORY.exists() else []; history.append({**result,"text":text,"length":len(clean)}); write_json(HISTORY, history[-200:]); return result
def monitoring() -> dict:
    history = json.loads(HISTORY.read_text()) if HISTORY.exists() else []; meta = metadata(); distribution = pd.Series([x["prediction"] for x in history]).value_counts().to_dict() if history else {}
    average = float(np.mean([x["length"] for x in history])) if history else 0; train_avg = float(meta.get("training_text_length",0)); ratio = abs(average-train_avg)/train_avg if train_avg and history else 0; drift = "DRIFT DETECTED" if ratio > .6 else "WARNING" if ratio > .3 else "NORMAL"
    return {"health":"Healthy" if meta.get("active_model") else "Needs training", "predictions":len(history), "distribution":distribution, "average_text_length":round(average,1), "model":meta.get("active_model"), "version":f"v{meta.get('version',0)}", "last_trained":meta.get("trained_at"), "drift":{"status":drift,"indicator":"Lightweight drift indicator based on average input length.","difference_ratio":round(ratio,3),"retraining_recommended": ratio > .6}, "history":history[-20:]}
def versions() -> dict: return {"current": metadata(), "available": sorted([p.name for p in VERSIONS_DIR.glob("v*")], key=lambda x:int(x[1:]))}
def rollback(version: str) -> dict:
    directory = VERSIONS_DIR / version
    if not directory.is_dir(): raise ValueError("Requested model version does not exist.")
    files = list(directory.glob("*_pipeline.joblib"))
    if not files: raise ValueError("The version has no model file.")
    source = files[0]; target = MODELS_DIR / source.name; shutil.copy2(source,target); meta = metadata(); meta.update(version=int(version[1:]), active_model=source.name.replace("_pipeline.joblib",""), active_path=str(target), rolled_back_at=now()); write_json(metadata_path(),meta); return meta
