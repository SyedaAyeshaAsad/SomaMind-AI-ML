# SomaMind — AI-Powered Wellness Support

**Context-aware wellness recommendations, behavioral pattern discovery and personalized daily insights in one application.**

SomaMind is an academic AI/ML project developed by **Syeda Ayesha Asad** and **Rubi Kiran**. It combines two independent Machine Learning applications within a single React interface to help users reflect on their everyday wellness experiences and understand changes in their recorded activity, sleep and stress.

## Inspiration and Motivation

Students and office workers often experience changes in energy, movement, sleep, perceived stress and everyday comfort due to demanding routines. Individual measurements or isolated descriptions of how someone feels do not always provide sufficient context.

We developed SomaMind to explore two complementary approaches to wellness support: understanding a person's current description and examining patterns in historical wellness records. Our goal is to make the results of Machine Learning understandable and accessible through a practical web application.

SomaMind is an academic prototype, not a medical diagnostic tool or treatment system.

## Project Overview

| Project | Objective | Machine Learning approach |
| :--- | :--- | :--- |
| **Project 1 — Context-Aware Wellness Activity Recommendation** | Interpret a free-text wellness check-in and retrieve relevant wellness activity suggestions. | TF-IDF and Logistic Regression |
| **Project 2 — Intelligent Wellness Pattern Discovery & Personalized Insights** | Discover recurring daily patterns and compare a selected day with both study records and earlier personal observations. | K-Means, Isolation Forest and robust statistical analysis |

The projects share a frontend but retain independent datasets, trained models, backend services and evaluation methods.

### Project 1 — Wellness Coach

The Wellness Coach allows users to describe everyday discomfort, tiredness or low energy using natural language. The trained text classifier identifies one of six wellness contexts:

- Headache
- Neck stiffness
- Shoulder tension
- Back discomfort
- Low energy
- General fatigue

The predicted context is used to retrieve suggestions from three predefined wellness groups:

- **Move:** gentle movement and activity suggestions.
- **Reset:** rest, breathing and relaxation suggestions.
- **Nourish:** hydration, meals and everyday routine suggestions.

The text classifier predicts a context rather than a medical condition or a directly learned treatment. The suggestion layer is kept separate and interpretable.

Read more: [Project 1 documentation](project1/README.md).

### Project 2 — Wellness Patterns and Personalized Insights

Project 2 analyzes daily steps, sleep score and self-reported stress to identify recurring patterns and provide two independent perspectives:

- **Population comparison:** finds the closest research-based pattern and checks whether the combination of measurements is statistically unusual relative to the development data.
- **Personal comparison:** checks whether individual measurements differ substantially from a person's own earlier records.

The application uses a four-cluster K-Means model, an Isolation Forest detector and a personal baseline based on the median and median absolute deviation (MAD). A minimum of 14 earlier recorded days is needed for personalized comparisons.

Read more: [Project 2 documentation](docs/PROJECT2_README.md).

## Application Features

The integrated web application contains five tabs.

| Tab | Description |
| :--- | :--- |
| **Wellness Coach** | Describe how you feel and receive context-based suggestions grouped under Move, Reset and Nourish. |
| **My Wellness** | View daily activity, sleep and stress trends, averages and period comparisons using local or fictional sample history. |
| **Wellness Patterns** | Explore four recurring patterns discovered in the research dataset and compare their typical measurements. |
| **Daily Log** | Add, edit and delete dated wellness measurements. Records are stored locally in SQLite. |
| **Daily Insights** | Enter a day's measurements and compare them with earlier records and the reference study population. |

### How to interpret Daily Insights

- **Closest wellness pattern:** the study pattern whose measurements most closely resemble the entered day.
- **Population unusualness:** whether the measurement combination crosses the model's statistical cutoff.
- **Personal deviation:** whether an individual measurement crosses the robust statistical threshold relative to earlier records.
- **Insufficient history:** there are not enough earlier records for a personal comparison.

These outputs are descriptive statistical insights. An unflagged day is not necessarily typical or healthy, and a flagged day does not indicate illness or risk.

## System Architecture

SomaMind uses one React frontend and two independent FastAPI backends. Vite routes requests to the appropriate local service.

```mermaid
flowchart TD
    U["User"] --> F["Shared React and Vite frontend"]
    F -->|"Text check-in / port 8000"| P1["Project 1 FastAPI"]
    F -->|"Daily measurements / port 8001"| P2["Project 2 FastAPI"]
    P1 --> C["TF-IDF + Logistic Regression"]
    C --> R["Context-based Move, Reset and Nourish suggestions"]
    P2 --> K["K-Means wellness patterns"]
    P2 --> I["Isolation Forest unusual-day detection"]
    P2 --> B["Chronological personal baseline"]
    L[("Local SQLite daily log")] <--> P2
    S[("Fictional sample history")] --> B
    R --> F
    K --> F
    I --> F
    B --> F
```

| Service | Working directory | Local URL |
| :--- | :--- | :--- |
| Shared frontend | `frontend/` | http://127.0.0.1:5174 |
| Project 1 API | `project1/` | http://127.0.0.1:8000 |
| Project 2 API | Repository root | http://127.0.0.1:8001 |

Models are loaded from saved Joblib artifacts; normal application usage does not retrain them. Project 2's personal observations are stored separately from the research data and fictional demonstration history.

## Technology Stack

| Component | Technology |
| :--- | :--- |
| Frontend | React, Vite, JavaScript, CSS |
| Backend | Python, FastAPI, Uvicorn |
| Machine Learning | Scikit-learn |
| Natural Language Processing | TF-IDF |
| Supervised Classification | Logistic Regression |
| Unsupervised Learning | K-Means, Isolation Forest |
| Statistical Analysis | Median, MAD, robust Z-score |
| Data Processing | Pandas, NumPy |
| Local Database | SQLite |
| Model Serialization | Joblib |
| Research and Visualization | Jupyter Notebook, Matplotlib, Plotly |
| Testing and Development | pytest, Node.js test runner, ESLint, Git, GitHub |

## Dataset and Evaluation

### Project 1

The project uses a purpose-built corpus of 300 labelled English text descriptions, balanced across six context categories, with 50 descriptions per category. TF-IDF and Logistic Regression were trained using a stratified 80:20 split (240 training examples and 60 test examples).

A reproducibility evaluation of the documented training recipe achieved 86.7% classification accuracy on the 60-example test partition. This is a result from the training recipe, not an independent evaluation of the distributed model artifact or evidence of recommendation effectiveness.

### Project 2

The project uses the publicly available [Dataset of University Students’ Stress and Anxiety Levels based on Questionnaires and Wearable Sensors](https://doi.org/10.5281/zenodo.18706837). Wearable measurements and questionnaires were aggregated and filtered to obtain 1,050 eligible participant-days from 32 individuals.

| Research partition | Participants | Daily observations |
| :--- | ---: | ---: |
| Development | 25 | 782 |
| Held out | 7 | 268 |
| Total | 32 | 1,050 |

The population models were selected using five participant-disjoint development folds and evaluated using the frozen held-out configuration.

| Evaluation measure | Result |
| :--- | ---: |
| Selected wellness clusters | 4 |
| Mean development validation silhouette | 0.279 |
| Held-out silhouette | 0.240 |
| Population flags (held out) | 18 / 268 (6.72%) |
| Assessable personal comparisons (held out) | 187 / 268 |
| Personal deviation flags (assessable held-out days) | 17 / 187 (9.09%) |

![Four development wellness pattern profiles](reports/clustering/primary_centroid_profiles.png)

The evaluation shows that population-level and personal comparisons provide complementary information. The absence of verified unusual-day labels and modest cluster separation limit the conclusions that can be drawn from these results. See the [held-out evaluation summary](reports/final_evaluation/held_out/held_out_summary.md).

## Getting Started

These instructions are for Windows and a fresh clone of the `main` branch.

### 1. Prerequisites

Install:

- [Git](https://git-scm.com/downloads)
- [Python 3.14.0 (64-bit)](https://www.python.org/downloads/release/python-3140/) with the Python launcher
- [Node.js 24 LTS](https://nodejs.org/) with npm

Visual Studio Code is optional. The approved Python version and scientific dependency pins are required for Project 2's model compatibility checks.

### 2. Clone the repository

Open PowerShell and run:

```powershell
git clone --branch main https://github.com/SyedaAyeshaAsad/SomaMind-AI-ML.git
cd SomaMind-AI-ML
```

### 3. Install dependencies

From the repository root:

```powershell
.\setup.bat
```

The script creates a shared virtual environment, installs the pinned Python dependencies for both backends and the React dependencies, verifies model artifacts and runs frontend checks.

You only need to repeat setup when dependencies change. The raw wearable-study files and retraining are not required for normal application use.

### 4. Start the application

```powershell
.\start.bat
```

This launches both FastAPI services and the shared React frontend. Once the startup checks pass, the application opens at **[http://127.0.0.1:5174](http://127.0.0.1:5174)**.

Use the fictional sample history to explore the application without entering real personal data.

### 5. Stop the application

```powershell
.\stop.bat
```

The shutdown script checks the expected server processes before stopping them. Alternatively, press Ctrl+C in each service window.

### API documentation

With the application running, FastAPI provides interactive API documentation:

- Project 1: http://127.0.0.1:8000/docs
- Project 2: http://127.0.0.1:8001/docs

If the installation fails, check the exact Python runtime, package-index availability and the original model artifacts. Do not silently upgrade the scientific libraries or bypass the model verification checks. Additional manual setup and verification instructions are available in the [integration guide](README_INTEGRATION.md).

## Repository Structure

```text
SomaMind-AI-ML/
├── backend/                  # Project 2 FastAPI service
├── frontend/                 # Shared React application
├── project1/                 # Project 1 backend, data and models
│   ├── backend/
│   ├── data/
│   ├── requirements.txt
│   └── README.md
├── src/                      # Project 2 data processing and ML modules
├── data/                     # Project 2 dataset directories
├── models/                   # Saved Project 2 pipelines and metadata
├── notebooks/                # Research and evaluation notebooks
├── reports/                  # Research results, figures and verification records
├── scripts/                  # Artifact and runtime verification utilities
├── tests/                    # Python automated tests
├── docs/
│   └── PROJECT2_README.md
├── requirements-lock.txt      # Pinned Python dependencies
├── setup.bat
├── start.bat
├── stop.bat
└── README.md
```

The two ML projects are independently maintained, while the root frontend provides a unified user experience.

## Future Work

1. Expand the text corpus with diverse, independently annotated wellness descriptions.
2. Evaluate suggestion relevance and usability with users and qualified reviewers.
3. Add optional time preferences and richer personalization to the Wellness Coach.
4. Integrate consent-based wearable data imports and longer wellness histories.
5. Investigate adaptive personal baselines and changes in routines over time.
6. Validate pattern discovery on larger and more representative datasets.
7. Explore links between historical insights and context-based wellness suggestions.
8. Improve accessibility, privacy, secure storage and user-account functionality for a potential future deployment.

## Limitations and Responsible Use

SomaMind is intended for local academic demonstrations and exploration of Machine Learning methods.

- The text corpus is small and purpose-built; real-world generalization and recommendation effectiveness have not been established.
- The research dataset represents a limited university-student cohort, and wearable measurements and self-reported scores have inherent limitations.
- Cluster membership and statistical flags do not indicate illness, a medical diagnosis or clinical risk.
- Personalized comparisons require sufficient earlier records. Fictional demonstration data are not personal history.
- Local logs should not be committed to Git. The application is not designed for public or multi-user deployment.

## Project Documentation

- [Project 1 — Context-Aware Wellness Activity Recommendation](project1/README.md)
- [Project 2 — Intelligent Wellness Pattern Discovery & Personalized Insights](docs/PROJECT2_README.md)
- [Integration, setup and verification guide](README_INTEGRATION.md)
- [Project 2 held-out evaluation](reports/final_evaluation/held_out/held_out_summary.md)
- [Research dataset on Zenodo](https://doi.org/10.5281/zenodo.18706837)

## Authors

**Syeda Ayesha Asad** — Intelligent Wellness Pattern Discovery & Personalized Insights (Project 2)

**Rubi Kiran** — Context-Aware Wellness Activity Recommendation (Project 1)

SomaMind was developed as a collaborative academic AI/ML project.
