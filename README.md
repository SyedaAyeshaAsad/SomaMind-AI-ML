# SomaMind-AI-ML — Project 2

**Intelligent Wellness Pattern Discovery & Personalized Insights using Machine Learning**

An AI/ML-based wellness analytics application that helps users understand their everyday activity, sleep and stress patterns through historical data, unsupervised machine learning and personalized comparisons.

## Inspiration

Every day, students and office workers experience changes in physical activity, sleep and perceived stress. While individual measurements can provide useful information, it is often difficult to understand how these measurements relate to one another or whether a particular day differs from a person's usual routine.

Project 2 was inspired by the idea of transforming daily wellness records into meaningful, understandable insights. Rather than relying on fixed wellness targets for everyone, the application considers both patterns observed in a research population and a person's own recorded history.

## Current Application

Project 2 is integrated into the SomaMind web application alongside Project 1's Wellness Coach. It connects a React frontend with a Python FastAPI backend, locally stored daily records and pre-trained Machine Learning models.

The application allows users to record their daily measurements, explore changes over time, discover common wellness patterns and compare a selected day with both their previous records and the reference study population.

## Core Concept and Motivation

The main concept is that wellness measurements should be interpreted in context. For example, a daily step count that is common in the study population may be unusual for a particular person. Similarly, a day that closely resembles a person's usual routine may still be an unusual combination of measurements in the reference dataset.

To explore these differences, Project 2 combines three complementary analytical approaches:

1. **Wellness Pattern Discovery:** identifies recurring combinations of activity, sleep and stress using K-Means clustering.
2. **Population-Level Unusual-Day Detection:** uses Isolation Forest to identify unusual combinations relative to the reference study data.
3. **Personalized Baseline Comparison:** uses robust statistics to determine whether individual measurements differ substantially from earlier personal records.

SomaMind is an academic wellness support prototype. It does not provide medical diagnosis, treatment, clinical risk assessment or evidence that a specific wellness pattern is healthy or unhealthy.

## What It Does

### My Wellness

Provides an overview of recorded daily wellness measurements and how they change over time.

- Displays average daily steps, sleep score and stress score.
- Visualizes trends and supports comparisons across selected time periods.
- Allows users to explore their own recorded history or explicitly labelled fictional sample data.

### Wellness Patterns

Displays the four recurring daily patterns identified in the research dataset.

- Describes each pattern using representative activity, sleep and stress measurements.
- Shows how frequently each pattern occurred among development observations.
- Allows users to compare patterns without treating them as permanent personality types or wellness ratings.

### Daily Log

Enables users to maintain their own daily wellness history.

- Records a date, daily steps, sleep score and stress score.
- Supports adding, editing and deleting daily entries.
- Stores records locally in SQLite, separately from the research dataset and fictional sample history.

### Daily Insights

Allows users to enter measurements for a selected day and receive two independent comparisons.

- Identifies the closest wellness pattern found in the study data.
- Indicates whether the combination of measurements is statistically unusual compared with the development population.
- Compares each measurement with the person's earlier records and highlights meaningful statistical deviations.
- Reports when insufficient history or undefined variability prevents a reliable personal comparison.

Checking a day does not automatically save it to the Daily Log. An unflagged measurement means that it did not cross the statistical threshold, not that it is necessarily typical or healthy.

### Planned Enhancements

Future development may include:

1. Automatic import of measurements from smartwatches and fitness trackers.
2. More diverse longitudinal datasets and additional external validation.
3. Adaptive personal baselines that account for changing routines.
4. More predefined fictional scenarios for demonstrations.
5. Long-term trend analysis and optional links to Project 1's wellness suggestions.
6. Consent-based user accounts, secure data storage, export and deletion options.
7. User studies to evaluate the usefulness and interpretability of the insights.

## Discovered Wellness Patterns

The current K-Means model identifies four descriptive patterns:

| Wellness pattern | Average daily steps | Average sleep score / 100 | Average stress score / 100 | Share of development days |
| :--- | ---: | ---: | ---: | ---: |
| Higher-stress days | 9,874 | 76.2 | 72.4 | 22.6% |
| Fewer steps, higher sleep scores | 5,732 | 80.8 | 26.2 | 32.2% |
| Lower sleep score days | 9,133 | 63.8 | 27.2 | 21.6% |
| More steps, lower stress | 15,486 | 77.1 | 20.7 | 23.5% |

These values describe 782 recorded development days. They are study averages, not recommended goals. A participant may experience different patterns on different days.

![Centroid profiles of the four development wellness patterns](../reports/clustering/primary_centroid_profiles.png)

## Main Features

1. Historical daily wellness dashboard.
2. Interactive comparison of activity, sleep and stress trends.
3. Machine Learning-based discovery of recurring wellness patterns.
4. Population-level unusual-day detection.
5. Personalized statistical baseline comparisons.
6. Local daily record management using SQLite.
7. Input validation, insufficient-history handling and optional technical details.
8. Fictional sample history for academic demonstrations.
9. React-based interface integrated with Project 1.
10. FastAPI backend and reusable saved ML pipelines.

## Technology Stack

| Component | Technology |
| :--- | :--- |
| **Frontend** | React, Vite, JavaScript, CSS |
| **Backend** | Python, FastAPI |
| **Machine Learning** | Scikit-learn |
| **Pattern Discovery** | K-Means clustering |
| **Unusual-Day Detection** | Isolation Forest |
| **Personalized Analysis** | Median, Median Absolute Deviation (MAD), robust Z-score |
| **Data Processing** | Pandas, NumPy |
| **Data Visualization** | React charts, Matplotlib, Plotly (research environment) |
| **Local Database** | SQLite |
| **Model Storage** | Joblib |
| **Development and Testing** | Jupyter Notebook, pytest, Node.js test runner, Git and GitHub |

## Machine Learning Approach

The current application uses unsupervised Machine Learning and chronological statistical analysis. The development process includes:

1. Collecting publicly available wearable measurements and daily questionnaire records.
2. Validating timestamps, removing ambiguous daily measurements and aggregating records to one observation per participant and date.
3. Filtering daily observations according to data completeness and recording coverage.
4. Exploring relationships between activity, sleep, stress and additional candidate features.
5. Splitting the dataset by participant into development and held-out partitions to avoid participant overlap.
6. Standardizing the selected features using training data only.
7. Comparing K-Means clustering configurations using five participant-disjoint development folds.
8. Selecting and training the final four-cluster K-Means model and Isolation Forest detector.
9. Computing chronological personal baselines using earlier records only.
10. Saving the trained pipelines, evaluating the frozen models and integrating them with the FastAPI backend.

### K-Means Clustering

The model groups similar daily observations using three standardized features: daily steps, sleep score and stress score. Four clusters were selected to provide interpretable descriptions of recurring daily patterns.

### Isolation Forest

The model identifies unusual combinations of these three measurements relative to the development data. The reference model uses 200 trees and a 5% training-tail configuration. This percentage is a model setting, not a medical anomaly prevalence estimate.

### Personalized Baseline

The application calculates a typical value and historical variability for each measurement using earlier records from the selected history.

- Minimum history: 14 recorded days.
- Maximum history: 30 recorded days.
- Lookback period: 60 calendar days before the selected date.
- A robust Z-score with an absolute value greater than 3.5 is flagged.

The selected day and any future records are excluded. Insufficient history or an undefined score is reported explicitly rather than treated as a normal result.

## System Architecture

| Step | Stage | Component | Action |
| :--- | :--- | :--- | :--- |
| **1** | **User Input** | React Frontend | User selects a date, history source and three wellness measurements. |
| **2** | **API Request** | Frontend → Backend | Sends the measurements to the FastAPI analysis endpoint. |
| **3** | **Data Preparation** | FastAPI + Pandas | Validates input and retrieves eligible earlier records. |
| **4** | **Population Analysis** | K-Means + Isolation Forest | Finds the closest study pattern and evaluates unusualness. |
| **5** | **Personal Analysis** | Median + MAD | Compares the selected measurements with earlier personal records. |
| **6** | **API Response** | FastAPI | Returns pattern, statistical flags, typical values and history status. |
| **7** | **Display Results** | React Frontend | Presents daily insights in understandable language. |

## Dataset

The project uses the publicly available [Dataset of University Students’ Stress and Anxiety Levels based on Questionnaires and Wearable Sensors](https://doi.org/10.5281/zenodo.18706837), collected using wearable measurements and daily self-reported questionnaires.

The original dataset includes daily steps, sleep scores, deep-sleep minutes, minute-level activity categories, stress scores and anxiety scores.

| Dataset detail | Value |
| :--- | ---: |
| Eligible daily observations | 1,050 |
| Participants represented | 32 |
| Development observations | 782 |
| Development participants | 25 |
| Held-out observations | 268 |
| Held-out participants | 7 |
| Development validation folds | 5 |
| Final model input features | 3 |

The three supported daily input features are:

| Feature | Meaning |
| :--- | :--- |
| Daily steps | Number of recorded steps for the selected day. |
| Sleep score | Recorded sleep score between 0 and 100. |
| Stress score | Self-reported stress score between 0 and 100. |

## Model Evaluation

The models were selected using development data and evaluated using a separate participant-disjoint held-out partition.

| Evaluation metric | Result |
| :--- | ---: |
| Mean development validation silhouette | 0.279 |
| Held-out silhouette | 0.240 |
| Occupied held-out clusters | 4 |
| Population unusual-day flags | 18 / 268 (6.72%) |
| Assessable personal comparisons | 187 / 268 (69.8%) |
| Personal deviation flags | 17 / 187 (9.09%) |
| Insufficient personal history | 81 / 268 |

The results demonstrate interpretable but overlapping daily patterns and the complementary nature of population-level and personal comparisons. The dataset does not provide verified anomaly or clinical labels; these metrics are not classification accuracy, diagnostic performance or proof of improved wellness.

For detailed results, see the [final held-out evaluation summary](../reports/final_evaluation/held_out/held_out_summary.md).

## Flow-Chart for System Architecture

```mermaid
flowchart LR
    A["1. User Input<br/>React Frontend"] --> B["2. API Request<br/>FastAPI"]
    B --> C["3. Validate Measurements"]
    C --> D["4. K-Means<br/>Closest Wellness Pattern"]
    C --> E["5. Isolation Forest<br/>Population Unusualness"]
    C --> F["6. Personal Baseline<br/>Median and MAD"]
    H[("Earlier Records<br/>SQLite or Fictional Sample")] --> F
    I[("Saved ML Pipelines<br/>Joblib")] --> D
    I --> E
    D --> G["7. Combine Results"]
    E --> G
    F --> G
    G --> J(["8. Display Daily Insights<br/>React Frontend"])
```

## Getting Started

Project 2 runs within the combined application on the `main` branch. Install Python 3.14.0 (64-bit) and Node.js 24 LTS, clone the repository and run the Windows scripts from the repository root:

```powershell
.\setup.bat
.\start.bat
```

Open [http://127.0.0.1:5174](http://127.0.0.1:5174). To stop the application, run `.\stop.bat`.

The application uses the existing saved models. Retraining and downloading the raw research dataset are not required for normal use. See the [integration and setup guide](../README_INTEGRATION.md) for additional information.
