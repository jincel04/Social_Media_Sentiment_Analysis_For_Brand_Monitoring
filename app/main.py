from __future__ import annotations
import io, logging, shutil
from pathlib import Path
import pandas as pd
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from app.services.dataset_service import dataset_guide, dataset_info, detect_columns, get_state, load_dataset, locate_dataset, quality_report, save_state
from app.services.ml_service import evaluation, metadata, monitoring, predict, preprocessing_status, rollback, train, versions
from app.utils.config import FRONTEND_DIR, MAX_UPLOAD_BYTES, RAW_DIR, ensure_directories
from app.utils.logging_config import configure_logging

ensure_directories(); configure_logging(); log = logging.getLogger(__name__)
app = FastAPI(title="ML Sentiment Analysis Lab", version="1.0.0", description="An academic, end-to-end text sentiment analysis laboratory.")
app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")
class TextRequest(BaseModel): text: str
class TrainRequest(BaseModel): model: str = "both"
class RollbackRequest(BaseModel): version: str

def safe(call):
    try: return call()
    except ValueError as exc: raise HTTPException(400, str(exc)) from exc
    except Exception as exc:
        log.exception("API error"); raise HTTPException(500, "Operation failed. Check the server log for details.") from exc

@app.on_event("startup")
def startup() -> None: locate_dataset(); log.info("Application started")
@app.get("/", include_in_schema=False)
def root(): return FileResponse(FRONTEND_DIR / "index.html")
@app.get("/api/health")
def health(): return {"status":"ok", "dataset_mode":get_state()["mode"], "model":metadata().get("active_model")}
@app.get("/api/dashboard")
def dashboard():
    info = safe(dataset_info); meta = metadata(); metrics = evaluation(); best = meta.get("active_model"); best_metrics = metrics.get(best,{})
    return {"dataset":info, "model":meta, "metrics":best_metrics, "monitoring":monitoring(), "stages":{"objective":"READY", "dataset":"READY", "preprocessing":"READY", "eda":"READY", "training":"COMPLETED" if best else "NOT STARTED", "evaluation":"COMPLETED" if best_metrics else "NOT STARTED", "deployment":"ACTIVE", "maintenance":"ACTIVE"}}
@app.post("/api/dataset/upload")
async def upload_dataset(file: UploadFile = File(...)):
    if not file.filename or Path(file.filename).suffix.lower() != ".csv": raise HTTPException(400,"Please upload a CSV file.")
    content = await file.read()
    if len(content) > MAX_UPLOAD_BYTES: raise HTTPException(400,"CSV exceeds the 10 MB upload limit.")
    try: df = pd.read_csv(io.BytesIO(content))
    except Exception as exc: raise HTTPException(400,"The uploaded file is not a readable CSV.") from exc
    if df.empty: raise HTTPException(400,"The CSV is empty.")
    destination = RAW_DIR / "uploaded_dataset.csv"; destination.write_bytes(content); text,target = detect_columns(df); state=get_state(); state.update(dataset_path=str(destination), mode="real", text_column=text, target_column=target); save_state(state); log.info("Dataset uploaded: %s", file.filename)
    return {"message":"Dataset uploaded. Confirm the detected columns below.", "info":dataset_info(df)}
@app.get("/api/dataset/info")
def info(): return safe(dataset_info)
@app.get("/api/dataset/preview")
def preview(): return safe(lambda: load_dataset().head(10).fillna("").to_dict(orient="records"))
@app.get("/api/dataset/quality")
def quality(): return safe(quality_report)
@app.get("/api/dataset/guide", summary="Explain labels and examples from the loaded dataset")
def guide(): return safe(dataset_guide)
@app.post("/api/preprocessing/run")
def preprocess(): return safe(preprocessing_status)
@app.get("/api/preprocessing/status")
def preprocess_status(): return safe(preprocessing_status)
@app.get("/api/eda/summary")
def eda_summary():
    def build():
        df=load_dataset(); state=get_state(); text=state.get("text_column"); target=state.get("target_column"); lengths=df[text].fillna("").astype(str).str.len() if text in df else pd.Series(dtype=int)
        return {"mode":state["mode"], "basic":{"mean_text_length":round(float(lengths.mean()),1) if len(lengths) else 0,"median_text_length":round(float(lengths.median()),1) if len(lengths) else 0}, "class_distribution":df[target].fillna("missing").astype(str).value_counts().to_dict() if target in df else {}, "text_lengths":lengths.tolist()[:1000]}
    return safe(build)
@app.get("/api/eda/top-words")
def top_words():
    def build():
        from sklearn.feature_extraction.text import CountVectorizer
        df=load_dataset(); col=get_state().get("text_column")
        if not col: return []
        matrix=CountVectorizer(stop_words="english", max_features=15).fit_transform(df[col].fillna("").astype(str)); words=CountVectorizer(stop_words="english", max_features=15).fit(df[col].fillna("").astype(str)).get_feature_names_out()
        counts=matrix.sum(axis=0).A1; return [{"word":w,"count":int(c)} for w,c in zip(words,counts)]
    return safe(build)
@app.post("/api/training/train")
def training(payload:TrainRequest): return safe(lambda:train(payload.model))
@app.get("/api/training/models")
def training_models(): return {"metadata":metadata(), "available":["logistic_regression","linear_svm"]}
@app.get("/api/evaluation/metrics")
def metrics(): return evaluation()
@app.get("/api/evaluation/confusion-matrix")
def matrix(): return {k:{"labels":v["labels"],"matrix":v["confusion_matrix"]} for k,v in evaluation().items()}
@app.get("/api/evaluation/errors")
def errors(): return {k:v.get("errors",[]) for k,v in evaluation().items()}
@app.post("/api/predict")
def prediction(payload:TextRequest): return safe(lambda:predict(payload.text))
@app.post("/api/predict/batch")
async def batch(file:UploadFile=File(...)):
    if not file.filename or Path(file.filename).suffix.lower() != ".csv": raise HTTPException(400,"Upload a CSV file.")
    try: frame=pd.read_csv(io.BytesIO(await file.read()))
    except Exception as exc: raise HTTPException(400,"Invalid CSV.") from exc
    text_col=get_state().get("text_column") if get_state().get("text_column") in frame else detect_columns(frame)[0]
    if not text_col: raise HTTPException(400,"Could not find a text column in the batch CSV.")
    frame["prediction"]=[safe(lambda value=value: predict(str(value)))["prediction"] for value in frame[text_col].fillna("")]
    output=io.StringIO(); frame.to_csv(output,index=False); return StreamingResponse(iter([output.getvalue()]), media_type="text/csv", headers={"Content-Disposition":"attachment; filename=predictions.csv"})
@app.get("/api/monitoring/summary")
def monitor(): return monitoring()
@app.get("/api/monitoring/history")
def history(): return {"history":monitoring()["history"]}
@app.post("/api/maintenance/retrain")
def retrain(): return safe(lambda:train("both"))
@app.get("/api/maintenance/versions")
def model_versions(): return versions()
@app.post("/api/maintenance/rollback")
def roll_back(payload:RollbackRequest): return safe(lambda:rollback(payload.version))
