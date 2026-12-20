# SomaMind-AI-ML
Two independent AI/ML applications for wellness context recognition and personalized habit analysis. An AI/ML-based wellness support project focused on understanding everyday wellness experiences and encouraging healthier habits through personalised recommendations.

## Inspiration
Every day, students and desk workers spend long hours studying, sitting, or working in front of screens. These routines can contribute to headaches, neck stiffness, shoulder tension, lower back discomfort, tiredness, and stress. People often respond to minor everyday discomfort by immediately reaching for over-the-counter painkillers or muscle relaxants. However, this approach may overlook underlying lifestyle factors such as poor posture, dehydration, limited physical activity, screen exposure, and demanding work routines.
SomaMind AI/ML was inspired by the idea of encouraging people to become more aware of their bodies and daily habits. The project aims to promote simple self-care activities and healthier choices through AI and ML. Its goal is to encourage users to pause, understand their current situation, and consider suitable wellness activities.

## Current Application
The web application is called "SomaSense AI". It is a web-based application that allows users to describe how they feel and receive personalised wellness activity suggestions based on the predicted category. It connects a React frontend with a Python FastAPI backend and a locally trained Machine Learning model.

## Core Concept and Motivation
Students and office workers often experience everyday discomfort and fatigue due to long working hours, limited movement, and demanding schedules. SomaMind AI aims to encourage awareness of these patterns and support healthier daily decisions. Instead of automatically relying on medication for minor everyday discomfort, users can explore simple self-care alternatives such as gentle movement, stretching, walking, hydration, and relaxation. The application uses Natural Language Processing (NLP) and Machine Learning to analyse user-provided descriptions and identify relevant wellness categories. SomaMind AI is an everyday wellness support prototype. It does not provide medical diagnosis or treatment.

## What It Does
SomaMind AI/ML is designed as a context-aware intelligent wellness support system. Users describe their current physical or general wellness experience through a text-based check-in. The Machine Learning model analyses the description and predicts the most relevant wellness category. Based on the predicted category, the application provides a personalised Three-Pillar Wellness Strategy:
### Move
Encourages gentle physical activities, including:
1. Short walking breaks.
2. Gentle stretching and movement.
3. Shoulder and neck relaxation.
4. Changes in sitting position.

### Reset
Encourages users to take mental and environmental breaks through:
1. Screen breaks.
2. Relaxation activities.
3. Slow breathing exercises.
4. Short periods of rest.

### Nourish
Promotes healthy daily habits through:
1. Drinking enough water.
2. Balanced meals and snacks.
3. Regular meal routines.
4. Consistent sleep habits.

### Planned Enhancements
Future development may include:
1. Interactive, targeted two-minute stretching guides.
2. Additional physical wellness categories, including arms and legs.
3. Emotional wellness check-ins for low mood and lack of motivation.
4. A Mindful Kitchen Quest with simple comfort-food recipes.
5. A Somatic Streak dashboard to track consecutive wellness check-ins and encourage healthy habits.
6. Personalised progress tracking and wellness activity history.
   
## Supported Wellness Categories
The current ML model recognises six categories:
1. Headache
2. Neck Stiffness
3. Shoulder Tension
4. Back Discomfort
5. Low Energy
6. General Fatigue

## Main Features
1. Text-based wellness check-in.
2. NLP-based text classification.
3. Machine Learning predictions using Logistic Regression.
4. Model confidence display.
5. Personalised recommendations under Move, Reset, and Nourish.
6. Input validation and clarification for empty or unclear descriptions.
7. React-based web interface.
8. FastAPI backend integration.

## Technology Stack

| Component | Technology |
| :--- | :--- |
| **Frontend** | React, Vite, JavaScript, CSS |
| **Backend** | Python, FastAPI |
| **Machine Learning** | Scikit-learn |
| **NLP** | TF-IDF Vectorizer |
| **Classification** | Logistic Regression |
| **Data Processing** | Pandas, NumPy |
| **Model Storage** | Joblib |
| **API Testing** | FastAPI Swagger UI |
| **Development Tools** | VS Code, Git, GitHub |

## Machine Learning Approach

The current model uses a supervised Machine Learning approach. The development process includes:
1. Creating a labelled dataset of user descriptions.
2. Cleaning and preparing the text data.
3. Converting text into numerical features using TF-IDF.
4. Training a Logistic Regression classifier.
5. Evaluating the model using a train-test split.
6. Saving the trained model using Joblib.
7. Integrating the model with the FastAPI backend.
<img width="798" height="194" alt="image" src="https://github.com/user-attachments/assets/ce9cc288-bf34-4436-8b39-2b0cbdbd9844" />

## System Architecture
| Step | Stage | Component | Action |
| :--- | :--- | :--- | :--- |
| **1** | **User Input** | React Frontend | User enters a wellness description |
| **2** | **API Request** | Frontend → Backend | Sends text input to the FastAPI endpoint |
| **3** | **ML Processing** | FastAPI + Joblib | Vectorizes text and runs the saved ML model |
| **4** | **Prediction** | Classifier | Predicts one of the 6 wellness categories |
| **5** | **Recommendation** | Recommendation Engine | Retrieves matching suggestions for the category |
| **6** | **API Response** | Backend → Frontend | Returns prediction, confidence score, and suggestions |
| **7** | **Display Results** | React Frontend | Renders the final output to the user |

## Dataset
The current dataset contains 300 labelled text examples:
6 wellness categories, 50 examples per category, 240 training examples, 60 testing examples, Balanced category distribution.

## Flow-Chart for System Architecture
```mermaid
%%{init: {'theme': 'base', 'themeVariables': { 'primaryColor': '#ffffff', 'primaryTextColor': '#000000', 'primaryBorderColor': '#000000', 'lineColor': '#000000'}}}%%
flowchart LR
    A["1. User Input<br/>React Frontend"] --> B["2. API Request<br/>Send to FastAPI"]
    B --> C["3. ML Processing<br/>Load Saved Model"]
    C --> D{"4. Prediction<br/>6 Wellness Categories"}
    D --> E["5. Recommendation<br/>Retrieve Suggestions"]
    E --> F["6. API Response<br/>Prediction & Score"]
    F --> G(["7. Display Results<br/>React Frontend UI"])
```
## Running the Application Locally
### Requirements:
1. Python 3.12
2. Node.js and npm
3. VS Code
### Step 1: Start the Backend
Backend URL:
http://127.0.0.1:8000

### Step 2: Start the Frontend
Frontend URL:
http://localhost:5173/

## Future Development
Planned improvements include:
1. My Progress dashboard.
2. Category frequency statistics.
3. Progress visualisation.
4. Somatic Streak tracking.
5. Interactive stretching guides.
6. Additional wellness categories.
7. Further dataset improvements and model evaluation.

## Disclaimer
SomaMind AI/ML is an academic wellness support prototype. Its predictions and recommendations are intended for general informational and wellness awareness purposes only.
The application does not diagnose, prevent, or treat medical conditions. Its recommendations are not a substitute for professional medical advice.

## Project Status
The current SomaSense AI prototype includes a working React frontend, FastAPI backend, trained Machine Learning model, and recommendation engine. The project is under active development, with additional dashboard and wellness features planned.










