<<<<<<< HEAD
# ML Sentiment Analysis Lab

An integrated academic project demonstrating the complete machine-learning lifecycle for customer-feedback sentiment analysis.

## Experiments

1. Objective definition — task, input/output, KPIs, limitations.
2. Dataset details — CSV upload, schema detection, quality report, preview.
3. Pre-processing — conservative text cleaning and leakage-safe TF-IDF pipeline.
4. EDA — real class, text-length, and top-word charts.
5. Training — Logistic Regression and Linear SVM.
6. Evaluation — held-out accuracy, macro F1, per-class metrics, negative recall, matrix and errors.
7. Deployment — FastAPI prediction and batch-prediction endpoints.
8. Maintenance — prediction history, lightweight drift indicator, retraining, versioning and rollback.

## Run

```powershell
python -m pip install -r requirements.txt
python run.py
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000) for the application and [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs) for interactive API docs.

## Dataset

The app starts in **Demo Mode** with a small intentionally labelled demonstration dataset. Upload the actual laboratory CSV on Experiment 2, or place one in `data/raw/`, to switch to Real Data Mode. Common text columns (`text`, `tweet`, `review`) and labels (`sentiment`, `label`, `airline_sentiment`) are detected automatically.

The uploaded dataset must have a usable text column and a label column with at least two classes. Confirm automatic detection in the Dataset page before training.

## Architecture

`CSV → validation/cleaning → train/test split → TF-IDF + classifier Pipeline → joblib model → FastAPI → HTML/CSS/JavaScript`

TF-IDF is fitted solely on the training split through scikit-learn `Pipeline`, avoiding train/test leakage. Saved joblib files contain both vectorizer and classifier.

## API

Key endpoints include `/api/dataset/upload`, `/api/preprocessing/status`, `/api/eda/summary`, `/api/training/train`, `/api/evaluation/metrics`, `/api/predict`, `/api/predict/batch`, `/api/monitoring/summary`, and `/api/maintenance/rollback`.

## Presentation flow

Open the dashboard, explain the lifecycle, inspect/upload data, view preprocessing and EDA, train both models, compare held-out metrics, make a live prediction, then show monitoring and version rollback. Every displayed dataset statistic, chart, metric, and prediction is computed by the backend rather than hard-coded.

## Limitations and future work

The drift signal is deliberately lightweight: it compares recent input text lengths against training data and is not a statistical guarantee. Future improvements could include better data schema selection, richer error analysis, authenticated deployment, and periodic evaluation with newly labeled data.
=======
# Social_Media_Sentiment_Analysis_For_Brand_Monitoring
A sentiment analysis project that analyzes social media posts to classify opinions as positive, negative, or neutral. It helps brands monitor their online reputation, understand customer feedback, track public sentiment, and make data-driven decisions to improve brand engagement and customer satisfaction.
>>>>>>> 30f4c52b03887c896be2cc3179b70a0d77c36c6f
