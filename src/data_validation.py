import numpy as np
import pandas as pd

from src.config import (
    KEY_COLUMNS,
    MIN_ACTIVITY_MINUTES,
    MINUTES_PER_DAY,
    INTEGER_FEATURES,
    SCORE_FEATURES,
    FINAL_DATASET_COLUMNS,
    AGGREGATION_QUALITY_COLUMNS,
    ACTIVITY_COLUMN_MAPPING
)

def validate_aggregated_schema(
    df: pd.DataFrame
) -> None:

    expected_columns = (
        FINAL_DATASET_COLUMNS
        + AGGREGATION_QUALITY_COLUMNS
    )

    missing_columns = (
        set(expected_columns) - set(df.columns)
    )

    if missing_columns:
        raise ValueError(
            f"Missing aggregated columns: {missing_columns}"
        )

    if df.empty:
        raise ValueError(
            "Aggregated dataset is empty."
        )

    if not df.columns.is_unique:
        raise ValueError(
            "Duplicate column names detected."
        )

    validate_daily_keys(df)

def validate_daily_keys(
    df: pd.DataFrame
) -> None:

    if df[KEY_COLUMNS].isna().any().any():
        raise ValueError(
            "Missing participant IDs or dates."
        )

    if df.duplicated(KEY_COLUMNS).any():
        raise ValueError(
            "Duplicate participant-day records."
        )

    participant_ids = (
        df["participant_id"].astype("string")
    )

    if participant_ids.str.strip().eq("").any():
        raise ValueError(
            "Empty participant IDs detected."
        )

    if not pd.api.types.is_datetime64_any_dtype(
        df["date"]
    ):
        raise ValueError(
            "Date column must contain datetime values."
        )

    if df["date"].dt.tz is not None:
        raise ValueError(
            "Date column must be timezone-naive."
        )

    if not df["date"].eq(
        df["date"].dt.normalize()
    ).all():
        raise ValueError(
            "Date column contains non-midnight times."
        )

def validate_numeric_features(
    df: pd.DataFrame,
    columns: list[str]
) -> None:

    for column in columns:

        if (
            not pd.api.types.is_numeric_dtype(df[column])
            or pd.api.types.is_bool_dtype(df[column])
        ):
            raise ValueError(
                f"{column}: Expected numerical values."
            )

        if df[column].isna().any():
            raise ValueError(
                f"{column}: Missing numerical values."
            )

        if not np.isfinite(
            df[column].to_numpy(dtype=float)
        ).all():
            raise ValueError(
                f"{column}: Non-finite values detected."
            )

def validate_range(
    df: pd.DataFrame,
    column: str,
    minimum: float,
    maximum: float
) -> None:

    invalid = ~df[column].between(
        minimum,
        maximum
    )

    if invalid.any():
        raise ValueError(
            f"{column}: {invalid.sum()} values "
            f"outside range [{minimum}, {maximum}]."
        )

def validate_integer_features(
    df: pd.DataFrame,
    columns: list[str]
) -> None:

    for column in columns:

        if (df[column] % 1 != 0).any():
            raise ValueError(
                f"{column}: Non-integer values detected."
            )

def validate_quality_indicators(
    df: pd.DataFrame
) -> None:

    quality_columns = [
        "sleep_record_count",
        "questionnaire_record_count",
        "conflicting_activity_minutes",
        "recorded_activity_minutes"
    ]

    validate_numeric_features(
        df,
        quality_columns
    )

    validate_integer_features(
        df,
        quality_columns
    )

    for column in [
        "sleep_record_count",
        "questionnaire_record_count"
    ]:

        validate_range(
            df, column, 1, np.inf
        )

    for column in [
        "conflicting_activity_minutes",
        "recorded_activity_minutes"
    ]:

        validate_range(
            df, column, 0, MINUTES_PER_DAY
        )

    total_minutes = (
        df["recorded_activity_minutes"]
        + df["conflicting_activity_minutes"]
    )

    if (total_minutes > MINUTES_PER_DAY).any():
        raise ValueError(
            "Total activity minutes exceed "
            "the duration of a day."
        )

def validate_ambiguity_markers(
    df: pd.DataFrame
) -> None:

    measurement_groups = {
        "sleep_record_count": [
            "sleep_score",
            "deep_sleep_minutes"
        ],
        "questionnaire_record_count": [
            "stress_score",
            "anxiety_score"
        ]
    }

    for count_column, features in (
        measurement_groups.items()
    ):

        ambiguous = df[count_column] > 1

        for feature in features:

            actual_missing = df[feature].isna()

            if not actual_missing.eq(
                ambiguous
            ).all():

                raise ValueError(
                    f"{feature}: Missing values do "
                    f"not match {count_column}."
                )

def filter_eligible_days(
    df: pd.DataFrame,
    min_activity_minutes: int = MIN_ACTIVITY_MINUTES
) -> tuple[pd.DataFrame, dict]:

    if (
        isinstance(min_activity_minutes, bool)
        or not isinstance(min_activity_minutes, int)
        or not 1 <= min_activity_minutes <= MINUTES_PER_DAY
    ):
        raise ValueError(
            "Invalid activity coverage threshold."
        )

    validate_aggregated_schema(df)
    validate_quality_indicators(df)
    validate_ambiguity_markers(df)

    initial_count = len(df)

    # Step 1: Filter by recording coverage.
    coverage_qualified = df.loc[
        df["recorded_activity_minutes"]
        >= min_activity_minutes
    ].copy()

    # Step 2: Remove ambiguous daily records.
    eligible = coverage_qualified.loc[
        (coverage_qualified["sleep_record_count"] == 1)
        &
        (
            coverage_qualified[
                "questionnaire_record_count"
            ] == 1
        )
    ].copy()

    # Record the effect of each filtering stage.
    report = {
        "minimum_activity_minutes":
            min_activity_minutes,

        "initial_observations":
            initial_count,

        "coverage_qualified_observations":
            len(coverage_qualified),

        "excluded_low_coverage":
            initial_count - len(coverage_qualified),

        "excluded_ambiguous_measurements":
            len(coverage_qualified) - len(eligible),

        "final_observations":
            len(eligible),

        "total_excluded":
            initial_count - len(eligible),

        "represented_participants":
            int(eligible["participant_id"].nunique()),

        "retention_percent":
            round(len(eligible) / initial_count * 100, 2)
    }

    # Retain only the agreed final schema.
    result = eligible[
        FINAL_DATASET_COLUMNS
    ].copy()

    result = result.sort_values(
        KEY_COLUMNS
    ).reset_index(drop=True)

    return result, report

def validate_final_dataset(
    df: pd.DataFrame,
    min_activity_minutes: int = MIN_ACTIVITY_MINUTES
) -> None:

    if df.empty:
        raise ValueError(
            "Final dataset is empty."
        )

    if df.columns.tolist() != FINAL_DATASET_COLUMNS:
        raise ValueError(
            "Unexpected final dataset schema."
        )

    validate_daily_keys(df)

    # No missing values are allowed.
    if df.isna().any().any():

        missing = df.isna().sum()

        raise ValueError(
            f"Missing final dataset values:\n"
            f"{missing[missing > 0]}"
        )

    numerical_columns = [
        column
        for column in FINAL_DATASET_COLUMNS
        if column not in KEY_COLUMNS
    ]

    validate_numeric_features(
        df,
        numerical_columns
    )

    validate_integer_features(
        df,
        INTEGER_FEATURES
    )

    # Validate score measurements.
    for column in SCORE_FEATURES:

        validate_range(
            df, column, 0, 100
        )

    validate_range(
        df,
        "daily_steps",
        0,
        np.inf
    )

    validate_range(
        df,
        "deep_sleep_minutes",
        0,
        MINUTES_PER_DAY
    )

    # Validate individual activity categories.
    for column in ACTIVITY_COLUMN_MAPPING.values():

        validate_range(
            df,
            column,
            0,
            MINUTES_PER_DAY
        )

    validate_range(
        df,
        "recorded_activity_minutes",
        min_activity_minutes,
        MINUTES_PER_DAY
    )

    validate_range(
        df, "active_ratio", 0, 1
    )

    validate_range(
        df, "activity_coverage_ratio", 0, 1
    )

    validate_range(
        df, "step_record_count", 1, np.inf
    )

    validate_range(
        df, "step_recording_span_hours", 0, 24
    )

    if (df["step_recording_span_hours"] >= 24).any():
        raise ValueError(
            "Step recording span must be "
            "less than 24 hours."
        )

    validate_feature_consistency(df)

def validate_feature_consistency(
    df: pd.DataFrame
) -> None:

    activity_columns = list(
        ACTIVITY_COLUMN_MAPPING.values()
    )

    # Check total recorded minutes.
    calculated_minutes = (
        df[activity_columns].sum(axis=1)
    )

    if not calculated_minutes.eq(
        df["recorded_activity_minutes"]
    ).all():

        raise ValueError(
            "Activity minutes do not match "
            "the recorded total."
        )

    # Check active ratio.
    active_minutes = (
        df["lightly_active_minutes"]
        + df["moderately_active_minutes"]
        + df["very_active_minutes"]
    )

    expected_active_ratio = (
        active_minutes
        / df["recorded_activity_minutes"]
    )

    if not np.allclose(
        df["active_ratio"],
        expected_active_ratio,
        rtol=0,
        atol=1e-9
    ):

        raise ValueError(
            "Incorrect active ratio detected."
        )

    # Check activity coverage ratio.
    expected_coverage = (
        df["recorded_activity_minutes"]
        / MINUTES_PER_DAY
    )

    if not np.allclose(
        df["activity_coverage_ratio"],
        expected_coverage,
        rtol=0,
        atol=1e-9
    ):

        raise ValueError(
            "Incorrect activity coverage ratio."
        )

    # A single step record cannot have a positive span.
    invalid_span = (
        (df["step_record_count"] == 1)
        &
        (df["step_recording_span_hours"] != 0)
    )

    if invalid_span.any():
        raise ValueError(
            "Invalid recording span for "
            "single step records."
        )

def prepare_final_dataset(
    aggregated_dataset: pd.DataFrame,
    min_activity_minutes: int = MIN_ACTIVITY_MINUTES
) -> tuple[pd.DataFrame, dict]:

    final_dataset, report = filter_eligible_days(
        aggregated_dataset,
        min_activity_minutes
    )

    validate_final_dataset(
        final_dataset,
        min_activity_minutes
    )

    report["final_columns"] = len(
        final_dataset.columns
    )

    report["missing_values"] = int(
        final_dataset.isna().sum().sum()
    )

    report["duplicate_daily_keys"] = int(
        final_dataset.duplicated(KEY_COLUMNS).sum()
    )

    report["first_date"] = (
        final_dataset["date"].min().strftime("%Y-%m-%d")
    )

    report["last_date"] = (
        final_dataset["date"].max().strftime("%Y-%m-%d")
    )

    return final_dataset, report