from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_FILE = (
    PROJECT_ROOT / "data" / "processed" / "hourly_measurements.csv"
)

OUTPUT_CSV = (
    PROJECT_ROOT / "data" / "processed" / "hourly_measurements_clean.csv"
)

OUTPUT_PARQUET = (
    PROJECT_ROOT / "data" / "processed" / "hourly_measurements_clean.parquet"
)

DUPLICATE_COLUMNS = [
    "sensor_id",
    "pollutant",
    "datetime_from_utc"
]


def main():

    print("\n========== CREATE CLEAN DATASET ==========")

    # Load original dataset
    df = pd.read_csv(INPUT_FILE)

    original_count = len(df)

    print(f"\nOriginal records: {original_count}")

    # Sort records for consistent output
    df = df.sort_values(
        by=["sensor_id", "pollutant", "datetime_from_utc", "source_file"],
        kind="stable"
    )

    # Identify duplicates
    duplicate_count = df.duplicated(
        subset=DUPLICATE_COLUMNS
    ).sum()

    print(f"Duplicate records found: {duplicate_count}")

    # Remove duplicate measurements, keeping the first copy
    clean_df = df.drop_duplicates(
        subset=DUPLICATE_COLUMNS,
        keep="first"
    ).copy()

    clean_count = len(clean_df)

    # Verify duplicates are removed
    remaining_duplicates = clean_df.duplicated(
        subset=DUPLICATE_COLUMNS
    ).sum()

    # Save cleaned dataset
    clean_df.to_csv(OUTPUT_CSV, index=False)
    clean_df.to_parquet(OUTPUT_PARQUET, index=False)

    print("\n========== CLEANING SUMMARY ==========")

    print(f"Original records: {original_count}")
    print(f"Duplicates removed: {original_count - clean_count}")
    print(f"Clean records: {clean_count}")
    print(f"Remaining duplicates: {remaining_duplicates}")

    print("\nRecords by city:")
    print(clean_df["city"].value_counts())

    print("\nRecords by pollutant:")
    print(clean_df["pollutant"].value_counts())

    print("\nSaved files:")
    print(OUTPUT_CSV)
    print(OUTPUT_PARQUET)

    print("\n========== CLEANING COMPLETED ==========")

if __name__ == "__main__":
    main()
