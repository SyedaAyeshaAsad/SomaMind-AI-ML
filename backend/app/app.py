
from pathlib import Path

import joblib
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from backend.app.recommendations import get_recommendations

# Project paths
BASE_DIR = Path(__file__).resolve().parents[2]

MODEL_PATH = (
    BASE_DIR
    / "backend"
    / "models"
    / "somamind_classifier.joblib"
)

# Load trained machine learning model
model = joblib.load(MODEL_PATH)

# Create FastAPI application
app = FastAPI(
    title="SomaMind AI API",
    description="Text classification API for SomaSense AI",
    version="1.0.0"
)

# Allow communication with React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Request structure
class WellnessRequest(BaseModel):
    text: str


# Health check endpoint
@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "message": "SomaMind AI API is running"
    }


# Text prediction endpoint
@app.post("/predict")
def predict_wellness(request: WellnessRequest):

    user_text = request.text.strip()

    if not user_text:
        return {
            "status": "needs_clarification",
            "message": "Please describe how you are feeling."
        }

    # Get predicted category
    prediction = model.predict([user_text])[0]

    # Get prediction confidence
    probabilities = model.predict_proba([user_text])[0]
    confidence = float(max(probabilities))

    # Ask for more information if confidence is low
    if confidence < 0.25:
        return {
            "status": "needs_clarification",
            "message": "Could you describe your experience in more detail?"
        }
# Get wellness recommendations
    suggestions = get_recommendations(prediction)
    return {
        "status": "success",
        "category": prediction,
        "confidence": round(confidence, 4),
        "recommendations": suggestions,
        "message": "Your description has been classified successfully."
    }
