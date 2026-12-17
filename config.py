import os
from dotenv import load_dotenv

load_dotenv()
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
DB_NAME = os.getenv("DB_NAME", "fake_job_detector")
SECRET_KEY = os.getenv("SECRET_KEY", "change-this-secret-key")
DEBUG = os.getenv("FLASK_DEBUG", "0") == "1"
PORT = int(os.getenv("PORT", "5000"))
MODEL_PATH = os.path.join(os.path.dirname(__file__), "model", "model.pkl")
