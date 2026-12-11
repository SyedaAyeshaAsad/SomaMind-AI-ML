from pathlib import Path

import pandas as pd

from src.config import (
    RAW_DATA_DIR,
    DATASET_FILES
)

EXPECTED_COLUMNS = {
    "sleep": [
        "timestamp",
        "overall_score",
        "deep_sleep_in_minutes"
    ],

    "steps": [
        "timestamp",
        "steps"
    ],

    "questions": [
        "timeStampScheduled",
        "timeStampSent",
        "timeStampStart",
        "timeStampStop",
        "originalTimeStampSent",
        "timeZoneOffset",
        "deltaUTC",
        "stress",
        "anxiety"
    ],

    "activity": [
        "timestamp",
        "level"
    ]
}

def discover_participants(
    data_dir: Path = RAW_DATA_DIR
) -> dict[str, Path]:

    if not data_dir.is_dir():
        raise FileNotFoundError(
            f"Dataset directory not found: {data_dir}"
        )

    participants = {}

    questionnaire_files = sorted(
        data_dir.rglob("daily_questions.csv")
    )

    for file in questionnaire_files:

        participant_folder = file.parent
        participant_id = participant_folder.name

        if participant_id in participants:
            raise ValueError(
                f"Duplicate participant ID: {participant_id}"
            )

        participants[participant_id] = (
            participant_folder
        )

    if not participants:
        raise ValueError(
            "No participant directories found."
        )

    return participants

def load_measurement_data(
    participants: dict[str, Path],
    measurement_type: str
) -> pd.DataFrame:

    if measurement_type not in DATASET_FILES:
        raise ValueError(
            f"Unknown measurement type: "
            f"{measurement_type}"
        )

    filename = DATASET_FILES[measurement_type]
    expected_columns = EXPECTED_COLUMNS[measurement_type]

    dataframes = []

    for participant_id, folder in participants.items():

        file_path = folder / filename

        if not file_path.exists():

            if measurement_type == "questions":
                raise FileNotFoundError(file_path)

            continue

        try:
            df = pd.read_csv(file_path)

        except pd.errors.EmptyDataError as error:
            raise ValueError(
                f"Empty CSV file: {file_path}"
            ) from error

        missing_columns = (
            set(expected_columns) - set(df.columns)
        )

        if missing_columns:
            raise ValueError(
                f"Missing columns in {file_path}: "
                f"{missing_columns}"
            )

        if df.empty:
            raise ValueError(
                f"No records in {file_path}"
            )

        df = df[expected_columns].copy()

        df["participant_id"] = participant_id

        dataframes.append(df)

    if not dataframes:
        raise ValueError(
            f"No records found for {measurement_type}"
        )

    return pd.concat(
        dataframes,
        ignore_index=True
    )

def load_all_datasets(
    data_dir: Path = RAW_DATA_DIR
) -> dict[str, pd.DataFrame]:

    participants = discover_participants(data_dir)

    datasets = {}

    for measurement_type in DATASET_FILES:

        datasets[measurement_type] = (
            load_measurement_data(
                participants,
                measurement_type
            )
        )

    return datasets

def get_dataset_summary(
    datasets: dict[str, pd.DataFrame]
) -> pd.DataFrame:

    summary = []

    for name, df in datasets.items():

        summary.append({
            "dataset": name,
            "rows": len(df),
            "columns": len(df.columns),
            "participants": (
                df["participant_id"].nunique()
            ),
            "missing_values": (
                df.isna().sum().sum()
            )
        })

    return pd.DataFrame(summary)

if __name__ == "__main__":

    datasets = load_all_datasets()

    summary = get_dataset_summary(datasets)

    print("\nRaw Dataset Summary\n")

    print(summary.to_string(index=False))