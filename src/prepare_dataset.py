import json

from src.config import (
    PROCESSED_DATA_FILE,
    DATA_QUALITY_REPORT_FILE,
    MIN_PERSONAL_HISTORY_DAYS
)

from src.data_loader import load_all_datasets

from src.data_cleaning import clean_all_datasets

from src.data_aggregation import (
    aggregate_all_datasets,
    merge_daily_datasets
)

from src.data_validation import prepare_final_dataset


def main():

    print("Step 1: Loading raw datasets...")

    raw_datasets = load_all_datasets()

    print("Step 2: Cleaning datasets...")

    cleaned_datasets = clean_all_datasets(
        raw_datasets
    )

    print("Step 3: Aggregating daily measurements...")

    daily_datasets = aggregate_all_datasets(
        cleaned_datasets
    )

    print("Step 4: Merging daily datasets...")

    aggregated_dataset = merge_daily_datasets(
        daily_datasets
    )

    print("Step 5: Filtering and validating dataset...")

    final_dataset, report = prepare_final_dataset(
        aggregated_dataset
    )

    # Calculate personal history availability.
    history = (
        final_dataset
        .groupby("participant_id")
        .size()
    )

    report["minimum_personal_history_days"] = (
        MIN_PERSONAL_HISTORY_DAYS
    )

    report["participants_with_sufficient_history"] = int(
        (history >= MIN_PERSONAL_HISTORY_DAYS).sum()
    )

    report["participants_with_additional_test_day"] = int(
        (history >= MIN_PERSONAL_HISTORY_DAYS + 1).sum()
    )

    # Ensure output directories exist.
    PROCESSED_DATA_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    DATA_QUALITY_REPORT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    print("Step 6: Saving processed dataset...")

    final_dataset.to_csv(
        PROCESSED_DATA_FILE,
        index=False,
        date_format="%Y-%m-%d"
    )

    with DATA_QUALITY_REPORT_FILE.open(
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            report,
            file,
            indent=4
        )

    print("\nData Quality Summary\n")

    print(json.dumps(report, indent=4))

    print("\nFinal dataset shape:", final_dataset.shape)

    print("\nDataset saved to:")
    print(PROCESSED_DATA_FILE)

    print("\nQuality report saved to:")
    print(DATA_QUALITY_REPORT_FILE)

    print("\nDataset preparation completed successfully.")


if __name__ == "__main__":
    main()