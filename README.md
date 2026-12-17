# JobShield – Fake Job and Internship Detection System Using Machine Learning

Frontend: HTML, CSS, JavaScript · Backend: Python, Flask, PyMongo · Database: MongoDB · ML: TF-IDF + Logistic Regression (scikit-learn)

## Modules
1. User Registration & Login (hashed passwords, sessions)
2. Dashboard & Menu (stats + recent checks)
3. Job & Internship Input
4. Result & Risk Analysis (ML probability + rule-based suspicious indicators)
5. Analysis History (stored in MongoDB, search, delete) + Account management

## Setup (Windows 10/11, VS Code)
1. Install Python 3.10+ and MongoDB Community Server (running on `mongodb://localhost:27017`).
2. Copy `.env.example` to `.env` and set your own `SECRET_KEY` / `MONGO_URI` (e.g. a MongoDB Atlas URI).
3. In the project folder:
   ```
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   ```
3. (Recommended) Download `fake_job_postings.csv` from Kaggle ("Real or Fake Job Posting Prediction" / EMSCAD) into `dataset/`.
   Without it, a small included sample dataset is used.
4. Train the model (prints Accuracy, Precision, Recall, F1-score):
   ```
   python train_model.py
   ```
5. Run: `python app.py` and open http://127.0.0.1:5000

## MongoDB collections (database `fake_job_detector`)
- `users`: name, email (unique), password (hash), created_at
- `analysis_history`: user_id, title, company, salary, job_type, description, requirements, ml_probability, risk_score, risk_level, label, indicators[], created_at

## Project structure
```
app.py            Flask routes
train_model.py    Dataset processing, training, evaluation
indicators.py     Suspicious-indicator rules
config.py         Mongo URI, secret key, model path
templates/        HTML pages
static/css, js    Styling and client-side scripts
dataset/          CSV datasets
model/            Saved model.pkl
```
