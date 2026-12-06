from __future__ import annotations
import json
from pathlib import Path
import pandas as pd
from app.utils.config import DEMO_DIR, RAW_DIR, RUNTIME_DIR

DEMO_ROWS = [
    ("The crew was kind and the flight was comfortable", "positive"), ("Excellent service and a smooth journey", "positive"),
    ("My luggage was lost and support was terrible", "negative"), ("Flight delayed for hours with no information", "negative"),
    ("The trip was okay and arrived on time", "neutral"), ("Average experience, nothing special", "neutral"),
    ("Helpful staff made a difficult delay better", "positive"), ("Cancelled flight and rude customer service", "negative"),
    ("The seat was normal and food was acceptable", "neutral"), ("Great boarding process and friendly staff", "positive"),
    ("I will avoid this airline after the awful delay", "negative"), ("It was a standard short flight", "neutral"),
    ("Wonderful experience, clean cabin and helpful crew", "positive"), ("No assistance after my connection was missed", "negative"),
    ("Nothing unusual happened on this flight", "neutral"),
]

def state_path() -> Path: return RUNTIME_DIR / "state.json"
def save_state(state: dict) -> None: state_path().write_text(json.dumps(state, indent=2), encoding="utf-8")
def get_state() -> dict:
    if state_path().exists(): return json.loads(state_path().read_text(encoding="utf-8"))
    demo = DEMO_DIR / "demo_sentiment.csv"
    if not demo.exists(): pd.DataFrame(DEMO_ROWS, columns=["text", "sentiment"]).to_csv(demo, index=False)
    state = {"dataset_path": str(demo), "mode": "demo", "text_column": "text", "target_column": "sentiment"}
    save_state(state); return state

def locate_dataset() -> dict:
    state = get_state()
    candidate = next(iter(RAW_DIR.glob("*.csv")), None)
    if candidate and state.get("mode") == "demo":
        df = pd.read_csv(candidate); text, target = detect_columns(df)
        state.update(dataset_path=str(candidate), mode="real", text_column=text, target_column=target); save_state(state)
    return state

def load_dataset() -> pd.DataFrame: return pd.read_csv(get_state()["dataset_path"])
def detect_columns(df: pd.DataFrame) -> tuple[str | None, str | None]:
    names = {str(c).lower(): str(c) for c in df.columns}
    text = next((names[k] for k in ("text", "tweet", "review", "content", "comment") if k in names), None)
    target = next((names[k] for k in ("sentiment", "airline_sentiment", "label", "target", "class") if k in names), None)
    text = text or next((str(c) for c in df.columns if df[c].dtype == "object"), None)
    target = target or next((str(c) for c in df.columns if df[c].nunique(dropna=True) <= 20 and str(c) != text), None)
    return text, target

def dataset_info(df: pd.DataFrame | None = None) -> dict:
    df = df if df is not None else load_dataset(); state = get_state(); text, target = state.get("text_column"), state.get("target_column")
    distribution = df[target].fillna("missing").astype(str).value_counts().to_dict() if target in df else {}
    return {"mode": state["mode"], "rows": len(df), "columns": len(df.columns), "column_names": list(map(str, df.columns)), "dtypes": {str(k): str(v) for k,v in df.dtypes.items()}, "missing": {str(k): int(v) for k,v in df.isna().sum().items()}, "duplicates": int(df.duplicated().sum()), "text_column": text, "target_column": target, "class_distribution": distribution}

def quality_report() -> dict:
    info = dataset_info(); cells = max(info["rows"] * info["columns"], 1); missing = sum(info["missing"].values()); score = round(max(0, 100 - 100 * (missing / cells) - 100 * (info["duplicates"] / max(info["rows"],1))), 1)
    return {"score": score, "missing_cells": missing, "duplicate_rows": info["duplicates"], "notes": ["Text and target columns are auto-detected; confirm them after upload."]}

def dataset_guide() -> dict:
    """Transparent, data-derived context for explaining the loaded dataset."""
    df = load_dataset(); state = get_state(); text_col, target_col = state.get("text_column"), state.get("target_column")
    if not text_col or not target_col or text_col not in df or target_col not in df:
        return {"available": False, "message": "A text and label column are needed to explain this dataset."}
    labels = df[target_col].fillna("missing").astype(str)
    examples = {str(label): df.loc[labels.eq(label), text_col].dropna().astype(str).head(2).tolist() for label in labels.value_counts().index}
    reason_col = next((str(col) for col in df.columns if str(col).lower().replace("_", "") in {"negativereason", "negativereasons"}), None)
    reasons = {}
    if reason_col:
        negative = df.loc[labels.str.lower().eq("negative"), reason_col].dropna().astype(str)
        negative = negative[negative.str.strip().ne("")]
        reasons = {str(k): int(v) for k, v in negative.value_counts().head(10).items()}
    return {"available": True, "text_column": text_col, "target_column": target_col, "total_rows": len(df), "label_counts": {str(k): int(v) for k,v in labels.value_counts().items()}, "examples": examples, "negative_reason_column": reason_col, "negative_reasons": reasons, "other_columns": [str(c) for c in df.columns if str(c) not in (text_col, target_col)]}
