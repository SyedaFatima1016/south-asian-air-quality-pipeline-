
from pathlib import Path
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_FILE = (
    PROJECT_ROOT / "data" / "processed"
    / "hourly_measurements_clean.csv"
)

OUTPUT_CSV = (
    PROJECT_ROOT / "data" / "processed"
    / "hourly_measurements_quality_checked.csv"
)

OUTPUT_PARQUET = (
    PROJECT_ROOT / "data" / "processed"
    / "hourly_measurements_quality_checked.parquet"
)

COVERAGE_THRESHOLD = 75


def main():

    print("\n========== ADD QUALITY INDICATORS ==========")

    df = pd.read_csv(INPUT_FILE)

    print(f"\nRecords loaded: {len(df)}")

    # Ensure numeric columns are numeric
    df["value"] = pd.to_numeric(df["value"], errors="coerce")
    df["coverage_percent"] = pd.to_numeric(
        df["coverage_percent"], errors="coerce"
    )

    # 1. Low coverage indicator
    df["is_low_coverage"] = (
        df["coverage_percent"] < COVERAGE_THRESHOLD
    )

    # 2. IQR outlier detection separately for each pollutant
    df["is_outlier_iqr"] = False
    df["outlier_lower_bound"] = pd.NA
    df["outlier_upper_bound"] = pd.NA

    print("\nCalculating IQR bounds by pollutant...")

    for pollutant in df["pollutant"].dropna().unique():

        mask = df["pollutant"] == pollutant
        values = df.loc[mask, "value"].dropna()

        if len(values) < 4:
            continue

        q1 = values.quantile(0.25)
        q3 = values.quantile(0.75)
        iqr = q3 - q1

        lower_bound = q1 - (1.5 * iqr)
        upper_bound = q3 + (1.5 * iqr)

        df.loc[mask, "outlier_lower_bound"] = lower_bound
        df.loc[mask, "outlier_upper_bound"] = upper_bound

        df.loc[mask, "is_outlier_iqr"] = (
            (df.loc[mask, "value"] < lower_bound)
            | (df.loc[mask, "value"] > upper_bound)
        )

        print(
            f"{pollutant}: "
            f"lower={lower_bound:.2f}, "
            f"upper={upper_bound:.2f}"
        )

    # 3. Combined review indicator
    df["quality_review_required"] = (
        df["is_low_coverage"] | df["is_outlier_iqr"]
    )

    # 4. Human-readable quality labels
    df["quality_issues"] = ""

    df.loc[
        df["is_low_coverage"], "quality_issues"
    ] += "low_coverage;"

    df.loc[
        df["is_outlier_iqr"], "quality_issues"
    ] += "potential_outlier;"

    df["quality_issues"] = (
        df["quality_issues"].str.rstrip(";")
    )

    # 5. Summary
    print("\n========== QUALITY SUMMARY ==========")

    print(f"Total records: {len(df)}")

    print(
        "Low coverage records:",
        int(df["is_low_coverage"].sum())
    )

    print(
        "Potential outliers:",
        int(df["is_outlier_iqr"].sum())
    )

    print(
        "Records requiring review:",
        int(df["quality_review_required"].sum())
    )

    print("\nOutliers by pollutant:")
    print(
        df[df["is_outlier_iqr"]]["pollutant"]
        .value_counts()
    )

    print("\nQuality review records by city:")
    print(
        df[df["quality_review_required"]]["city"]
        .value_counts()
    )

    # 6. Save outputs
    df.to_csv(OUTPUT_CSV, index=False)
    df.to_parquet(OUTPUT_PARQUET, index=False)

    print("\nSaved files:")
    print(OUTPUT_CSV)
    print(OUTPUT_PARQUET)

    print("\n========== QUALITY INDICATORS COMPLETED ==========")


if __name__ == "__main__":
    main()
