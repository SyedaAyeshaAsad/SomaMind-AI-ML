import pandas as pd

from src.config import (
    KEY_COLUMNS,
    MINUTES_PER_DAY,
    ACTIVITY_LEVELS,
    ACTIVITY_COLUMN_MAPPING,
    FINAL_DATASET_COLUMNS,
    AGGREGATION_QUALITY_COLUMNS
)

from src.data_loader import load_all_datasets
from src.data_cleaning import clean_all_datasets

def aggregate_single_record_data(
    df: pd.DataFrame,
    measurement_mapping: dict[str, str],
    count_column: str
) -> pd.DataFrame:

    # Count records for each participant-day.
    record_counts = (
        df.groupby(KEY_COLUMNS)
        .size()
        .reset_index(name=count_column)
    )

    # Identify days containing exactly one record.
    single_records = df.loc[
        ~df.duplicated(
            subset=KEY_COLUMNS,
            keep=False
        ),
        KEY_COLUMNS + list(measurement_mapping.keys())
    ].copy()

    # Rename measurement columns.
    single_records = single_records.rename(
        columns=measurement_mapping
    )

    # Retain all participant-days, including ambiguous ones.
    result = record_counts.merge(
        single_records,
        on=KEY_COLUMNS,
        how="left",
        validate="one_to_one"
    )

    return result

def aggregate_sleep_data(
    df: pd.DataFrame
) -> pd.DataFrame:

    return aggregate_single_record_data(
        df=df,

        measurement_mapping={
            "overall_score": "sleep_score",
            "deep_sleep_in_minutes": "deep_sleep_minutes"
        },

        count_column="sleep_record_count"
    )

def aggregate_steps_data(
    df: pd.DataFrame
) -> pd.DataFrame:

    daily_steps = (
        df.groupby(KEY_COLUMNS)
        .agg(
            daily_steps=("steps", "sum"),

            step_record_count=("steps", "size"),

            first_record=("datetime_utc", "min"),

            last_record=("datetime_utc", "max")
        )
        .reset_index()
    )

    daily_steps["step_recording_span_hours"] = (
        daily_steps["last_record"]
        - daily_steps["first_record"]
    ).dt.total_seconds() / 3600

    daily_steps = daily_steps.drop(
        columns=[
            "first_record",
            "last_record"
        ]
    )

    return daily_steps

def aggregate_questionnaire_data(
    df: pd.DataFrame
) -> pd.DataFrame:

    return aggregate_single_record_data(
        df=df,

        measurement_mapping={
            "stress": "stress_score",
            "anxiety": "anxiety_score"
        },

        count_column="questionnaire_record_count"
    )

def aggregate_activity_data(
    df: pd.DataFrame
) -> pd.DataFrame:

    # Convert timestamps into minute-level keys.
    activity = df.assign(
        minute=df["datetime_utc"].dt.floor("min")
    )

    minute_keys = KEY_COLUMNS + ["minute"]

    activity = activity[
        minute_keys + ["level"]
    ].copy()

    # Retain every original participant-day.
    daily_index = (
        activity.groupby(KEY_COLUMNS)
        .size()
        .index
    )

    # Count the same category only once per minute.
    activity = activity.drop_duplicates(
        subset=minute_keys + ["level"]
    )

    # Identify minutes containing conflicting categories.
    conflict_mask = activity.duplicated(
        subset=minute_keys,
        keep=False
    )

    conflicting_minutes = (
        activity.loc[conflict_mask, minute_keys]
        .drop_duplicates()
        .groupby(KEY_COLUMNS)
        .size()
        .reindex(daily_index, fill_value=0)
    )

    # Exclude conflicting minutes from activity totals.
    valid_activity = activity.loc[
        ~conflict_mask
    ]

    # Count valid minutes for each activity category.
    daily_activity = (
        valid_activity
        .groupby(KEY_COLUMNS + ["level"])
        .size()
        .unstack(fill_value=0)
        .reindex(
            index=daily_index,
            columns=ACTIVITY_LEVELS,
            fill_value=0
        )
    )

    # Rename categorical columns.
    daily_activity = daily_activity.rename(
        columns=ACTIVITY_COLUMN_MAPPING
    )

    activity_columns = list(
        ACTIVITY_COLUMN_MAPPING.values()
    )

    # Calculate total recorded activity minutes.
    daily_activity["recorded_activity_minutes"] = (
        daily_activity[activity_columns].sum(axis=1)
    )

    # Calculate total active minutes.
    active_minutes = (
        daily_activity["lightly_active_minutes"]
        + daily_activity["moderately_active_minutes"]
        + daily_activity["very_active_minutes"]
    )

    # Avoid division by zero for days without valid minutes.
    denominator = (
        daily_activity["recorded_activity_minutes"]
        .where(
            daily_activity["recorded_activity_minutes"] > 0
        )
    )

    daily_activity["active_ratio"] = (
        active_minutes / denominator
    )

    # Calculate recording completeness.
    daily_activity["activity_coverage_ratio"] = (
        daily_activity["recorded_activity_minutes"]
        / MINUTES_PER_DAY
    )

    daily_activity["conflicting_activity_minutes"] = (
        conflicting_minutes
    )

    daily_activity = daily_activity.reset_index()

    daily_activity.columns.name = None

    return daily_activity

def merge_daily_datasets(
    daily_datasets: dict[str, pd.DataFrame]
) -> pd.DataFrame:

    merged = (
        daily_datasets["sleep"]
        .merge(
            daily_datasets["steps"],
            on=KEY_COLUMNS,
            how="inner",
            validate="one_to_one"
        )
        .merge(
            daily_datasets["questions"],
            on=KEY_COLUMNS,
            how="inner",
            validate="one_to_one"
        )
        .merge(
            daily_datasets["activity"],
            on=KEY_COLUMNS,
            how="inner",
            validate="one_to_one"
        )
    )

    if merged.empty:
        raise ValueError(
            "No overlapping participant-days found."
        )

    if merged.duplicated(KEY_COLUMNS).any():
        raise ValueError(
            "Duplicate participant-day records "
            "found after merging."
        )

    # Establish a consistent column order.
    expected_columns = (
        FINAL_DATASET_COLUMNS
        + AGGREGATION_QUALITY_COLUMNS
    )

    merged = merged[expected_columns]

    merged = merged.sort_values(
        KEY_COLUMNS
    ).reset_index(drop=True)

    return merged

def aggregate_all_datasets(
    cleaned_datasets: dict[str, pd.DataFrame]
) -> dict[str, pd.DataFrame]:

    aggregators = {
        "sleep": aggregate_sleep_data,
        "steps": aggregate_steps_data,
        "questions": aggregate_questionnaire_data,
        "activity": aggregate_activity_data
    }

    missing_datasets = (
        set(aggregators) - set(cleaned_datasets)
    )

    if missing_datasets:
        raise ValueError(
            f"Missing datasets: {missing_datasets}"
        )

    daily_datasets = {}

    for name, aggregator in aggregators.items():

        daily_datasets[name] = aggregator(
            cleaned_datasets[name]
        )

    return daily_datasets

def get_aggregation_summary(
    cleaned_datasets: dict[str, pd.DataFrame],
    daily_datasets: dict[str, pd.DataFrame]
) -> pd.DataFrame:

    summary = []

    for name, daily_df in daily_datasets.items():

        cleaned_df = cleaned_datasets[name]

        summary.append({
            "dataset": name,

            "cleaned_records": len(cleaned_df),

            "daily_records": len(daily_df),

            "participants": (
                daily_df["participant_id"].nunique()
            ),

            "average_records_per_day": round(
                len(cleaned_df) / len(daily_df),
                2
            ),

            "duplicate_daily_keys": (
                daily_df.duplicated(KEY_COLUMNS).sum()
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

    print("Aggregating daily measurements...")

    daily_datasets = aggregate_all_datasets(
        cleaned_datasets
    )

    summary = get_aggregation_summary(
        cleaned_datasets,
        daily_datasets
    )

    print("\nAggregation Summary\n")

    print(summary.to_string(index=False))

    print("\nMerging daily datasets...")

    merged_dataset = merge_daily_datasets(
        daily_datasets
    )

    print("\nMerged Dataset Summary\n")

    print("Shape:", merged_dataset.shape)

    print(
        "Participants:",
        merged_dataset["participant_id"].nunique()
    )

    print(
        "Duplicate daily keys:",
        merged_dataset.duplicated(KEY_COLUMNS).sum()
    )

    print(
        "Ambiguous sleep days:",
        (merged_dataset["sleep_record_count"] > 1).sum()
    )

    print(
        "Ambiguous questionnaire days:",
        (
            merged_dataset["questionnaire_record_count"] > 1
        ).sum()
    )

    print(
        "Conflicting activity minutes:",
        merged_dataset["conflicting_activity_minutes"].sum()
    )

    print("\nFirst five observations:\n")

    print(merged_dataset.head().to_string(index=False))

    print("\nDaily aggregation completed successfully.")