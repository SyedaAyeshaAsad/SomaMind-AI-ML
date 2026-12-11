import numpy as np
import pandas as pd

from src.config import (
    STUDY_TIMEZONE,
    STANDARD_QUESTIONNAIRE_OFFSET,
    ACTIVITY_LEVELS
)

from src.data_loader import load_all_datasets

def validate_required_fields(
    df: pd.DataFrame,
    columns: list[str],
    dataset_name: str
) -> None:

    if df.empty:
        raise ValueError(
            f"{dataset_name}: Dataset is empty."
        )

    missing_columns = set(columns) - set(df.columns)

    if missing_columns:
        raise ValueError(
            f"{dataset_name}: Missing columns: "
            f"{missing_columns}"
        )

    missing_values = df[columns].isna().sum()

    invalid_columns = missing_values[
        missing_values > 0
    ]

    if not invalid_columns.empty:
        raise ValueError(
            f"{dataset_name}: Missing values detected:\n"
            f"{invalid_columns}"
        )

def validate_numeric_column(
    df: pd.DataFrame,
    column: str,
    minimum: float,
    maximum: float,
    dataset_name: str,
    integer_only: bool = False
) -> None:

    values = pd.to_numeric(
        df[column],
        errors="coerce"
    )

    invalid_mask = (
        values.isna()
        | ~np.isfinite(values)
        | (values < minimum)
        | (values > maximum)
    )

    if integer_only:
        invalid_mask = (
            invalid_mask
            | (values % 1 != 0)
        )

    if invalid_mask.any():

        examples = df.loc[
            invalid_mask,
            ["participant_id", column]
        ].head(5)

        raise ValueError(
            f"{dataset_name}: Invalid values "
            f"in '{column}': "
            f"{invalid_mask.sum()}\n"
            f"{examples}"
        )

    if integer_only:
        df[column] = values.astype("int64")
    else:
        df[column] = values

def validate_duplicates(
    df: pd.DataFrame,
    key_columns: list[str],
    dataset_name: str
) -> None:

    duplicate_mask = df.duplicated(
        subset=key_columns,
        keep=False
    )

    if duplicate_mask.any():

        examples = df.loc[
            duplicate_mask,
            key_columns
        ].head(10)

        raise ValueError(
            f"{dataset_name}: Duplicate measurement "
            f"keys detected. "
            f"Affected rows: {duplicate_mask.sum()}\n"
            f"{examples}"
        )

def convert_fitbit_timestamps(
    df: pd.DataFrame,
    dataset_name: str
) -> pd.DataFrame:

    df = df.copy()

    validate_required_fields(
        df,
        ["participant_id", "timestamp"],
        dataset_name
    )

    # Require explicit timezone information.
    timestamp_strings = df["timestamp"].astype("string")

    has_timezone = timestamp_strings.str.contains(
        r"(?:Z|[+-]\d{2}:\d{2})$",
        regex=True,
        na=False
    )

    if not has_timezone.all():
        raise ValueError(
            f"{dataset_name}: Timestamps without "
            "explicit timezone information detected."
        )

    # Convert source timestamps into UTC datetimes.
    df["datetime_utc"] = pd.to_datetime(
        df["timestamp"],
        format="ISO8601",
        utc=True,
        errors="coerce"
    )

    if df["datetime_utc"].isna().any():
        raise ValueError(
            f"{dataset_name}: Invalid timestamps detected."
        )

    # Convert UTC into the study reference timezone.
    df["datetime_local"] = (
        df["datetime_utc"]
        .dt.tz_convert(STUDY_TIMEZONE)
        .dt.tz_localize(None)
    )

    # Extract the local calendar date.
    df["date"] = (
        df["datetime_local"]
        .dt.normalize()
        .astype("datetime64[ns]")
    )

    return df

def convert_questionnaire_timestamps(
    df: pd.DataFrame
) -> pd.DataFrame:

    df = df.copy()

    validate_required_fields(
        df,
        [
            "participant_id",
            "timeStampScheduled",
            "timeZoneOffset"
        ],
        "questions"
    )

    validate_numeric_column(
        df,
        "timeStampScheduled",
        0,
        np.inf,
        "questions",
        integer_only=True
    )

    validate_numeric_column(
        df,
        "timeZoneOffset",
        -12 * 3600,
        14 * 3600,
        "questions",
        integer_only=True
    )

    # m-Path encodes the local clock reading.
    df["datetime_local"] = pd.to_datetime(
        df["timeStampScheduled"],
        unit="s",
        errors="coerce"
    )

    if df["datetime_local"].isna().any():
        raise ValueError(
            "questions: Invalid scheduled timestamps."
        )

    # Calculate the actual UTC instant.
    offsets = pd.to_timedelta(
        df["timeZoneOffset"],
        unit="s"
    )

    df["datetime_utc"] = (
        df["datetime_local"] - offsets
    ).dt.tz_localize("UTC")

    # Use the scheduled local calendar date.
    df["date"] = (
        df["datetime_local"]
        .dt.normalize()
        .astype("datetime64[ns]")
    )

    return df

def clean_sleep_data(
    df: pd.DataFrame
) -> pd.DataFrame:

    df = df.copy()

    validate_required_fields(
        df,
        [
            "participant_id",
            "timestamp",
            "overall_score",
            "deep_sleep_in_minutes"
        ],
        "sleep"
    )

    validate_numeric_column(
        df,
        "overall_score",
        0,
        100,
        "sleep"
    )

    validate_numeric_column(
        df,
        "deep_sleep_in_minutes",
        0,
        1440,
        "sleep"
    )

    df = convert_fitbit_timestamps(
        df,
        "sleep"
    )

    validate_duplicates(
        df,
        ["participant_id", "datetime_utc"],
        "sleep"
    )

    df = df.sort_values(
        ["participant_id", "datetime_utc"]
    ).reset_index(drop=True)

    return df

def clean_steps_data(
    df: pd.DataFrame
) -> pd.DataFrame:

    df = df.copy()

    validate_required_fields(
        df,
        [
            "participant_id",
            "timestamp",
            "steps"
        ],
        "steps"
    )

    validate_numeric_column(
        df,
        "steps",
        0,
        np.inf,
        "steps",
        integer_only=True
    )

    df = convert_fitbit_timestamps(
        df,
        "steps"
    )

    validate_duplicates(
        df,
        ["participant_id", "datetime_utc"],
        "steps"
    )

    df = df.sort_values(
        ["participant_id", "datetime_utc"]
    ).reset_index(drop=True)

    return df

def clean_activity_data(
    df: pd.DataFrame
) -> pd.DataFrame:

    df = df.copy()

    validate_required_fields(
        df,
        [
            "participant_id",
            "timestamp",
            "level"
        ],
        "activity"
    )

    # Standardize categorical strings.
    df["level"] = (
        df["level"]
        .astype("string")
        .str.strip()
        .str.upper()
    )

    invalid_mask = ~df["level"].isin(
        ACTIVITY_LEVELS
    )

    if invalid_mask.any():

        invalid_levels = (
            df.loc[invalid_mask, "level"]
            .unique()
            .tolist()
        )

        raise ValueError(
            f"activity: Invalid activity levels: "
            f"{invalid_levels}"
        )

    df = convert_fitbit_timestamps(
        df,
        "activity"
    )

    validate_duplicates(
        df,
        ["participant_id", "datetime_utc"],
        "activity"
    )

    df = df.sort_values(
        ["participant_id", "datetime_utc"]
    ).reset_index(drop=True)

    return df

def clean_questionnaire_data(
    df: pd.DataFrame
) -> pd.DataFrame:

    df = df.copy()

    validate_required_fields(
        df,
        [
            "participant_id",
            "timeStampScheduled",
            "timeZoneOffset",
            "stress",
            "anxiety"
        ],
        "questions"
    )

    validate_numeric_column(
        df,
        "stress",
        0,
        100,
        "questions"
    )

    validate_numeric_column(
        df,
        "anxiety",
        0,
        100,
        "questions"
    )

    df = convert_questionnaire_timestamps(df)

    validate_duplicates(
        df,
        [
            "participant_id",
            "timeStampScheduled"
        ],
        "questions"
    )

    # Retain only standard-offset questionnaires.
    df = df.loc[
        df["timeZoneOffset"]
        == STANDARD_QUESTIONNAIRE_OFFSET
    ].copy()

    if df.empty:
        raise ValueError(
            "questions: No questionnaires remain "
            "after timezone filtering."
        )

    validate_duplicates(
        df,
        ["participant_id", "datetime_utc"],
        "questions"
    )

    df = df.sort_values(
        ["participant_id", "datetime_utc"]
    ).reset_index(drop=True)

    return df

def clean_all_datasets(
    datasets: dict[str, pd.DataFrame]
) -> dict[str, pd.DataFrame]:

    cleaners = {
        "sleep": clean_sleep_data,
        "steps": clean_steps_data,
        "questions": clean_questionnaire_data,
        "activity": clean_activity_data
    }

    missing_datasets = (
        set(cleaners) - set(datasets)
    )

    if missing_datasets:
        raise ValueError(
            f"Missing datasets: {missing_datasets}"
        )

    cleaned_datasets = {}

    for name, cleaner in cleaners.items():

        cleaned_datasets[name] = cleaner(
            datasets[name]
        )

    return cleaned_datasets

def get_cleaning_summary(
    raw_datasets: dict[str, pd.DataFrame],
    cleaned_datasets: dict[str, pd.DataFrame]
) -> pd.DataFrame:

    summary = []

    for name, cleaned_df in cleaned_datasets.items():

        raw_df = raw_datasets[name]

        summary.append({
            "dataset": name,

            "raw_rows": len(raw_df),

            "cleaned_rows": len(cleaned_df),

            "excluded_rows": (
                len(raw_df) - len(cleaned_df)
            ),

            "participants": (
                cleaned_df["participant_id"].nunique()
            ),

            "first_date": (
                cleaned_df["date"].min()
            ),

            "last_date": (
                cleaned_df["date"].max()
            ),

            "missing_values": (
                cleaned_df.isna().sum().sum()
            )
        })

    return pd.DataFrame(summary)

if __name__ == "__main__":

    print("Loading raw datasets...")

    raw_datasets = load_all_datasets()

    print("Cleaning datasets...")

    cleaned_datasets = clean_all_datasets(
        raw_datasets
    )

    summary = get_cleaning_summary(
        raw_datasets,
        cleaned_datasets
    )

    print("\nData Cleaning Summary\n")

    print(summary.to_string(index=False))

    print("\nDate column data types:")

    for name, df in cleaned_datasets.items():

        print(
            f"{name}: {df['date'].dtype}"
        )

    print("\nData cleaning completed successfully.")