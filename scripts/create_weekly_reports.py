"""Create eight template-based lab reports for the sentiment analysis project."""
from copy import deepcopy
from pathlib import Path
import shutil
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import RGBColor

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = Path(r"C:\Users\rohit\Desktop\Social Media Sentiment Analysis for Brand Monitoring\docs\week_1\Week 1 Assignment.docx")
OUT = ROOT / "docs"

PROJECT_FACTS = [
    ("Project", "ML Sentiment Analysis Lab for Airline Brand Monitoring"),
    ("Dataset", "Twitter US Airline Sentiment dataset; 14,640 labelled tweets"),
    ("Input", "text column containing the passenger tweet"),
    ("Target", "airline_sentiment: negative, neutral, or positive"),
    ("Technology", "Python, FastAPI, pandas, scikit-learn, joblib, HTML, CSS and JavaScript"),
    ("Repository", "app/, frontend/, data/, models/, reports/, runtime/, tests/ and scripts/"),
]

REPORTS = {
1: ("Objective Definition", [
    ("Aim", "To define the business problem, machine learning task, inputs, outputs, stakeholders and success criteria for social media sentiment analysis used in airline brand monitoring."),
    ("Problem Statement", "Airlines receive thousands of public tweets about delayed flights, baggage, customer service and satisfaction. Reading each tweet manually is slow and can delay action on serious complaints. The project automatically classifies airline-related tweets as negative, neutral or positive so that teams can identify customer opinion at scale."),
    ("Project Objective", "Develop an end-to-end web application that accepts a tweet, predicts its sentiment using a trained machine learning pipeline, displays evaluation evidence and monitors incoming predictions. The system is designed as one connected lifecycle rather than eight unrelated programs."),
    ("Machine Learning Problem", "This is supervised multiclass text classification. The training data contains a tweet in the text column and a human-provided label in airline_sentiment. The model learns an association between language patterns and the three labels. It does not infer a universal truth; it learns the labeling pattern represented by the dataset."),
    ("Input and Output", "Input: a customer tweet such as 'My flight was delayed for five hours and no one helped.' Output: the predicted class, the selected model, model version and either confidence or a decision score. For Logistic Regression, a probability-based confidence is available."),
    ("Success Criteria and KPIs", "Accuracy measures overall correctness. Macro precision, macro recall and macro F1 give equal weight to all three classes. Macro F1 is the main model-selection metric because the classes are imbalanced. Negative recall is highlighted because failing to identify dissatisfied customers is harmful for brand monitoring."),
    ("Stakeholders and Limitations", "Marketing, public relations, customer support and brand-management teams can use the output as a prioritization signal. Tweets may include sarcasm, mixed opinions, informal spelling, URLs and missing context. The dataset concerns US airlines, therefore results should not be assumed to transfer unchanged to another industry."),
    ("Result and Conclusion", "The objective is well-defined as an explainable, reproducible and deployable sentiment-classification system. The next experiment studies the data that will be used to train it."),
]),
2: ("Dataset Details", [
    ("Aim", "To inspect, understand and document the Twitter US Airline Sentiment dataset used by the project."),
    ("Dataset Description", "The loaded real dataset contains 14,640 airline-related tweets. The prediction input is text and the target is airline_sentiment. The target classes are negative (9,178 tweets), neutral (3,099 tweets) and positive (2,363 tweets). This is an imbalanced three-class dataset, which is why Macro F1 is more informative than accuracy alone."),
    ("Important Columns", "tweet_id is an identifier. text is the customer tweet used as model input. airline_sentiment is the label predicted by the model. airline identifies the carrier. negativereason explains many negative labels, for example Customer Service Issue, Late Flight, Cancelled Flight and Lost Luggage. The project intentionally excludes airline, user name and negativereason from prediction input to prevent information leakage."),
    ("How Labels Represent Sentiment", "Negative tweets generally express dissatisfaction, complaints, delays, cancellations, lost baggage or poor service. Positive tweets express appreciation, helpful service or a good experience. Neutral tweets are usually factual questions, requests for information or text without a clear opinion. The labels are existing human annotations and may occasionally contain ambiguous or sarcastic examples."),
    ("Data Quality Checks", "The application reads CSV files, shows row and column counts, data types, missing values, duplicate rows, preview records, class distribution and a data-quality score. It auto-detects likely text and target columns, while still exposing them for confirmation after upload."),
    ("Class Imbalance and Risks", "Negative tweets are the majority class. A model that predicts negative too often can achieve misleading accuracy, so the evaluation must compare class-level scores. The test split is stratified when class counts allow it, preserving label representation in training and testing."),
    ("Result and Conclusion", "The real dataset is suitable for supervised sentiment classification. Its target and text columns are clearly identified, its class imbalance is understood, and auxiliary columns are reserved for explanation rather than model input."),
]),
3: ("Data Pre-processing", [
    ("Aim", "To prepare tweet text for modelling without removing useful sentiment signals or creating train-test leakage."),
    ("Methodology", "Rows missing either text or the target are removed for training. Duplicate text-label rows are removed. Text is lowercased, repeated whitespace is normalized, web links are replaced with URL, user mentions with USER, and hashtag markers are removed while retaining the hashtag word. This conservative approach preserves words such as 'delay', 'lost', 'great' and 'terrible'."),
    ("Train Test Split", "The usable labelled rows are split with random_state 42. For the real dataset the application used 11,561 training rows and 2,891 unseen test rows. The split occurs before TF-IDF fitting. Thus, vocabulary and feature weights are learned only from training tweets."),
    ("Feature Extraction", "TfidfVectorizer converts cleaned tweets into numerical TF-IDF features using unigrams and bigrams. A word receives more weight when it is important in a tweet but not common across every tweet. Bigrams help capture short phrases such as 'lost luggage' or 'customer service'."),
    ("Leakage Prevention", "Cleaning and TF-IDF are packaged inside a scikit-learn Pipeline with the classifier. The complete pipeline is saved with joblib. This guarantees that training and live prediction use the same processing steps and prevents fitting the vectorizer on test data."),
    ("Implementation", "The cleaning function is in app/ml/preprocessing.py. The training-data validation and Pipeline construction are in app/services/ml_service.py. The frontend invokes /api/preprocessing/status to show before and after statistics."),
    ("Result and Conclusion", "The prepared dataset is reproducible, text-only and suitable for model training. No test-set vocabulary is leaked into the training process."),
]),
4: ("Data Exploration EDA", [
    ("Aim", "To explore the distribution, completeness and language characteristics of the loaded sentiment dataset before modelling."),
    ("Exploratory Analysis Performed", "The application creates a class-distribution chart, text-length plot and top-word chart from the currently loaded CSV. It also reports missing values, duplicate rows, column types, row count and label percentages. These visualizations are calculated by the backend and are not hard-coded screenshots."),
    ("Class Distribution", "The real data contains 9,178 negative, 3,099 neutral and 2,363 positive tweets. The strong negative majority reflects that social-media support channels receive many complaints. It motivates macro averaging and negative-recall monitoring."),
    ("Negative Topic Analysis", "The negative-reason field is not used as a feature. It is an explanatory field used to understand label context. The largest recorded categories are Customer Service Issue (2,910), Late Flight (1,665), Can't Tell (1,190), Cancelled Flight (847) and Lost Luggage (724)."),
    ("Text Characteristics", "Tweets are short, informal and noisy. Mentions, shortened URLs, capital letters, punctuation, spelling differences and sarcasm appear in the text. The preprocessing strategy therefore normalizes only structural noise instead of aggressively deleting words that can carry sentiment."),
    ("Implementation", "EDA endpoints include /api/eda/summary and /api/eda/top-words. Chart.js renders the returned data in the Experiment 4 page. The Dataset page also explains labels using real examples from the current CSV."),
    ("Result and Conclusion", "EDA confirmed class imbalance and the importance of service, delay, cancellation and baggage issues. The observations guided the metric choice and the conservative preprocessing strategy."),
]),
5: ("Model Training", [
    ("Aim", "To train fast, interpretable and reproducible classical machine-learning models for three-class tweet sentiment classification."),
    ("Models Selected", "Two pipeline-compatible models are implemented: Logistic Regression with TF-IDF and Linear SVM with TF-IDF. These methods are suitable for sparse text features, train quickly on a CPU and can be explained using influential linear features."),
    ("Training Procedure", "The application validates text and labels, performs a stratified train-test split where possible, creates a TF-IDF plus model Pipeline, fits it only on training data and saves the complete trained pipeline with joblib. Training is started from the Experiment 5 page through POST /api/training/train."),
    ("Real Training Evidence", "The active real-data model is Logistic Regression, version v2. It was trained using 11,561 rows and evaluated on 2,891 held-out rows. The saved artifact is models/logistic_regression_pipeline.joblib together with models/model_metadata.json."),
    ("Reproducibility", "The project fixes random_state to 42, stores model metadata and records model version, training time, data mode, training rows, test rows and timestamp. The Pipeline avoids a mismatch between offline features and live prediction features."),
    ("User Interface and Files", "The user can choose Logistic Regression, Linear SVM or Train Both. The frontend shows completion state, selected model, size of training and test data, timing and metrics. Core code is located in app/services/ml_service.py and app/ml/preprocessing.py."),
    ("Result and Conclusion", "Training created a reusable, versioned model pipeline. The next experiment compares the model using unseen test data rather than training accuracy."),
]),
6: ("Model Evaluation", [
    ("Aim", "To measure model performance fairly on held-out data and inspect important mistakes."),
    ("Evaluation Method", "Predictions are generated only for the unseen test split. The application computes accuracy, macro precision, macro recall, macro F1, per-class metrics, negative recall, confusion matrix and misclassified examples. Macro F1 is the primary selection metric because the dataset is imbalanced."),
    ("Observed Logistic Regression Results", "On the real held-out test set, Logistic Regression achieved accuracy 78.62%, macro precision 72.97%, macro recall 73.54%, macro F1 73.23% and negative recall 85.48%. Negative-class performance is higher than neutral and positive performance because negative language is both common and often explicit in this dataset."),
    ("Per Class Interpretation", "For negative tweets, precision was 87.25%, recall 85.48% and F1 86.36%. Neutral tweets obtained recall 63.62% and F1 61.66%. Positive tweets obtained recall 71.52% and F1 71.68%. The differences show why a single accuracy value is insufficient."),
    ("Confusion Matrix", "The negative row was [1554, 195, 69], meaning 1,554 negative tweets were correctly identified while some were confused with neutral or positive. The complete matrix and error examples are available through /api/evaluation/confusion-matrix and /api/evaluation/errors."),
    ("Error Analysis", "Short, sarcastic and context-dependent tweets are difficult. A phrase such as 'thanks' can be genuine or sarcastic. Some factual questions also contain complaint words. These cases demonstrate a limit of bag-of-words-style features, not a failure of the API."),
    ("Result and Conclusion", "The selected Logistic Regression pipeline meets the academic project objective and provides strong negative recall. The error analysis identifies neutral ambiguity and sarcasm as improvement areas."),
]),
7: ("Deployment", [
    ("Aim", "To deploy the trained sentiment-analysis application as an accessible web service with a live frontend and documented API."),
    ("Architecture", "FastAPI serves the frontend and REST API from one application. Vanilla HTML, CSS and JavaScript provide the dashboard and experiment pages. The backend loads the saved joblib Pipeline, cleans new text with the same preprocessing logic and returns a real prediction."),
    ("API Endpoints", "Key endpoints are GET /api/health, POST /api/dataset/upload, GET /api/dataset/info, POST /api/training/train, GET /api/evaluation/metrics, POST /api/predict, POST /api/predict/batch, GET /api/monitoring/summary and POST /api/maintenance/rollback. FastAPI documentation is available at /docs."),
    ("Live Prediction", "The deployment page sends text such as 'The airline lost my luggage and customer service was terrible.' to POST /api/predict. The response contains the predicted sentiment, active model, version, timestamp and either confidence or decision score. The displayed answer is generated by the backend rather than hard-coded in the page."),
    ("Batch Prediction", "A CSV can be uploaded to POST /api/predict/batch. The application detects a text column, predicts each non-empty row, appends a prediction column and returns a downloadable CSV."),
    ("Vercel Deployment", "The application is deployed at https://ml-sentiment-analysis-lab.vercel.app. api/index.py exports the FastAPI application for Vercel and vercel.json routes traffic to it. The deployment is intentionally in Demo Mode because the private real CSV is not published."),
    ("Deployment Limitation", "Vercel functions use temporary storage. The demo and API work, but uploaded CSVs, trained models, monitoring history and versions can reset when a serverless instance is recycled. Persistent cloud storage would be needed for a production-grade system."),
    ("Result and Conclusion", "The project is successfully deployed with a functioning frontend, API health endpoint and automatically generated API documentation."),
]),
8: ("Continuous Update and Maintenance", [
    ("Aim", "To monitor prediction activity, identify lightweight drift signals, retrain models when appropriate and support rollback to earlier versions."),
    ("Monitoring Design", "The application records prediction count, class distribution, average cleaned-text length, recent prediction history, active model, model version and training timestamp. GET /api/monitoring/summary provides the monitoring dashboard data."),
    ("Lightweight Drift Indicator", "Recent average text length is compared with the training-data average. A difference above 30% gives WARNING and above 60% gives DRIFT DETECTED. This is explicitly described as a lightweight heuristic, not statistical proof of drift. It indicates when retraining should be considered."),
    ("Retraining", "The Retrain Model button calls POST /api/maintenance/retrain. It reruns the real training pipeline, saves new artifacts, updates metadata and increments the model version. Retraining should be triggered only after reviewing data quality and labelled feedback, not merely because the indicator changes."),
    ("Model Versioning and Rollback", "Each training version is stored beneath models/versions/vN/. The active model is recorded in models/model_metadata.json. The rollback endpoint copies a selected previous pipeline into the active location and updates metadata, so rollback changes actual prediction behavior rather than only changing a label in the interface."),
    ("Logging and Robustness", "Application startup, upload, training and API errors are logged. Input validation rejects empty prediction text, unreadable CSV files, files above the configured limit and attempts to predict before training. The Demo Mode fallback keeps the project demonstrable even without the original CSV."),
    ("Future Improvements", "A production version should use persistent object storage and a database, scheduled performance evaluation on newly labelled data, formal statistical drift tests, access control and a review workflow for high-priority negative feedback."),
    ("Result and Conclusion", "The project includes a practical maintenance cycle: observe inputs, identify possible drift, retrain using controlled data, version the model and roll back safely when necessary."),
]),
}

def remove_paragraph(paragraph):
    element = paragraph._element
    element.getparent().remove(element)

def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr(); shd = OxmlElement("w:shd"); shd.set(qn("w:fill"), fill); tc_pr.append(shd)

def set_cell_border(cell):
    tc_pr = cell._tc.get_or_add_tcPr(); borders = OxmlElement("w:tcBorders")
    for edge in ("top", "left", "bottom", "right"):
        node = OxmlElement(f"w:{edge}"); node.set(qn("w:val"), "single"); node.set(qn("w:sz"), "4"); node.set(qn("w:color"), "D9D9D9"); borders.append(node)
    tc_pr.append(borders)

def style_table(table):
    for row in table.rows:
        for cell in row.cells: set_cell_border(cell)
    for cell in table.rows[0].cells:
        set_cell_shading(cell, "1F4E78")
        for run in cell.paragraphs[0].runs:
            run.font.color.rgb = RGBColor(255, 255, 255)
            run.font.bold = True

def add_heading(doc, text):
    p = doc.add_paragraph(style="Heading 3")
    p.paragraph_format.space_before = 12
    p.paragraph_format.space_after = 5
    run = p.add_run(text)
    run.bold = True

def add_body(doc, text):
    p = doc.add_paragraph(style="Normal")
    p.paragraph_format.space_after = 6
    p.paragraph_format.line_spacing = 1.15
    p.add_run(text)

def add_facts(doc):
    add_heading(doc, "Project Components Used")
    table = doc.add_table(rows=1, cols=2)
    table.rows[0].cells[0].text = "Component"; table.rows[0].cells[1].text = "Real Project Detail"
    for key, value in PROJECT_FACTS:
        cells = table.add_row().cells; cells[0].text = key; cells[1].text = value
    style_table(table)

def build(number, title, sections):
    week_dir = OUT / f"week_{number}"; week_dir.mkdir(parents=True, exist_ok=True)
    out_path = week_dir / f"Week {number} Assignment.docx"
    shutil.copy2(TEMPLATE, out_path)
    doc = Document(out_path)
    start = next(i for i, p in enumerate(doc.paragraphs) if p.text.strip() == "Experiment 1")
    for p in list(doc.paragraphs[start:]): remove_paragraph(p)
    doc.add_page_break()
    heading = doc.add_paragraph(style="Heading 2"); heading.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = heading.add_run(f"Experiment {number}"); run.bold = True
    subtitle = doc.add_paragraph(style="Heading 3"); subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subtitle.add_run(title).bold = True
    for section, body in sections:
        add_heading(doc, section)
        add_body(doc, body)
    add_facts(doc)
    doc.core_properties.title = f"Week {number} Assignment {title}"
    doc.core_properties.author = "Rohit Yadav"
    doc.core_properties.subject = "Application of Machine Learning in Industry Lab"
    doc.save(out_path)

for week, (title, sections) in REPORTS.items():
    build(week, title, sections)
print(f"Created {len(REPORTS)} reports in {OUT}")
