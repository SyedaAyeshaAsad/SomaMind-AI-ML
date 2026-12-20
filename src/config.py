from pathlib import Path
from datetime import timezone, timedelta


# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATA_DIR = PROJECT_ROOT / "data"

RAW_DATA_DIR = DATA_DIR / "raw" / "ssaqs"
INTERIM_DATA_DIR = DATA_DIR / "interim"
PROCESSED_DATA_DIR = DATA_DIR / "processed"

REPORTS_DIR = PROJECT_ROOT / "reports"
MODELS_DIR = PROJECT_ROOT / "models"

PROCESSED_DATA_FILE = (
    PROCESSED_DATA_DIR / "daily_observations.csv"
)


# Timezone configuration
STUDY_TIMEZONE_OFFSET_HOURS = -6

STUDY_TIMEZONE = timezone(
    timedelta(hours=STUDY_TIMEZONE_OFFSET_HOURS)
)

STANDARD_QUESTIONNAIRE_OFFSET = -21600


# Data quality configuration
MIN_ACTIVITY_MINUTES = 480
MINUTES_PER_DAY = 1440

MIN_PERSONAL_HISTORY_DAYS = 14


# Machine learning configuration
RANDOM_STATE = 42

BASIC_FEATURES = [
    "daily_steps",
    "sleep_score",
    "stress_score"
]

EXTENDED_FEATURES = [
    "daily_steps",
    "sleep_score",
    "stress_score",
    "anxiety_score",
    "deep_sleep_minutes",
    "active_ratio"
]

BEHAVIOR_FEATURES = [
    "daily_steps",
    "sleep_score",
    "deep_sleep_minutes",
    "active_ratio"
]


# Activity categories
ACTIVITY_LEVELS = [
    "SEDENTARY",
    "LIGHTLY_ACTIVE",
    "MODERATELY_ACTIVE",
    "VERY_ACTIVE"
]


# Raw dataset definitions
DATASET_FILES = {
    "sleep": "sleep.csv",
    "steps": "steps.csv",
    "questions": "daily_questions.csv",
    "activity": "activity_level.csv"
}

KEY_COLUMNS = ["participant_id", "date"]

ACTIVITY_COLUMN_MAPPING = {
    "SEDENTARY": "sedentary_minutes",
    "LIGHTLY_ACTIVE": "lightly_active_minutes",
    "MODERATELY_ACTIVE": "moderately_active_minutes",
    "VERY_ACTIVE": "very_active_minutes"
}

FINAL_DATASET_COLUMNS = [
    "participant_id",
    "date",
    "daily_steps",
    "sleep_score",
    "deep_sleep_minutes",
    "stress_score",
    "anxiety_score",
    "sedentary_minutes",
    "lightly_active_minutes",
    "moderately_active_minutes",
    "very_active_minutes",
    "active_ratio",
    "recorded_activity_minutes",
    "activity_coverage_ratio",
    "step_record_count",
    "step_recording_span_hours"
]

AGGREGATION_QUALITY_COLUMNS = [
    "sleep_record_count",
    "questionnaire_record_count",
    "conflicting_activity_minutes"
]

INTEGER_FEATURES = [
    "daily_steps",
    "sedentary_minutes",
    "lightly_active_minutes",
    "moderately_active_minutes",
    "very_active_minutes",
    "recorded_activity_minutes",
    "step_record_count"
]

SCORE_FEATURES = [
    "sleep_score",
    "stress_score",
    "anxiety_score"
]

DATA_QUALITY_REPORT_FILE = (
    REPORTS_DIR / "data_quality_summary.json"
)

PARTICIPANT_SPLIT_FILE = PROCESSED_DATA_DIR / "participant_split.json"
CV_N_SPLITS = 5