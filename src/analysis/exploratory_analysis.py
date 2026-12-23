from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# ==========================================
# PROJECT PATHS
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
AGGREGATED_DIR = PROJECT_ROOT / "data" / "aggregated"

OUTPUT_DIR = PROJECT_ROOT / "reports"
FIGURES_DIR = OUTPUT_DIR / "figures"

HOURLY_FILE = (
    PROCESSED_DIR / "hourly_measurements_quality_checked.csv"
)

DAILY_FILE = (
    AGGREGATED_DIR / "daily_city_averages.csv"
)

WEEKLY_FILE = (
    AGGREGATED_DIR / "weekly_city_averages.csv"
)

# ==========================================
# PLOT SETTINGS
# ==========================================

sns.set_theme(style="whitegrid")

plt.rcParams["figure.figsize"] = (12, 6)
plt.rcParams["axes.titlesize"] = 14
plt.rcParams["axes.labelsize"] = 11

# ==========================================
# LOAD DATA
# ==========================================

def load_data():

    print("\n========== LOADING DATA ==========")

    required_files = [
        HOURLY_FILE,
        DAILY_FILE,
        WEEKLY_FILE
    ]

    for file in required_files:
        if not file.exists():
            raise FileNotFoundError(
                f"Required file not found: {file}"
            )

    hourly = pd.read_csv(HOURLY_FILE)
    daily = pd.read_csv(DAILY_FILE)
    weekly = pd.read_csv(WEEKLY_FILE)

    print(f"Hourly records loaded: {len(hourly)}")
    print(f"Daily records loaded: {len(daily)}")
    print(f"Weekly records loaded: {len(weekly)}")

    # Convert date columns
    hourly["datetime_from_local"] = pd.to_datetime(
        hourly["datetime_from_local"],
        errors="coerce",
        utc=True
    )

    daily["local_date"] = pd.to_datetime(
        daily["local_date"],
        errors="coerce"
    )

    weekly["week_start"] = pd.to_datetime(
        weekly["week_start"],
        errors="coerce"
    )

    return hourly, daily, weekly

# ==========================================
# 1. DATA AVAILABILITY
# ==========================================

def analyze_data_availability(hourly):

    print("\n========== DATA AVAILABILITY ==========")

    availability = (
        hourly.groupby(["city", "pollutant"])
        .size()
        .reset_index(name="total_readings")
    )

    print("\nReadings by city and pollutant:")
    print(
        availability.pivot(
            index="city",
            columns="pollutant",
            values="total_readings"
        ).fillna(0).to_string()
    )

    plt.figure(figsize=(12, 6))

    sns.barplot(
        data=availability,
        x="city",
        y="total_readings",
        hue="pollutant"
    )

    plt.title("Hourly Data Availability by City and Pollutant")
    plt.xlabel("City")
    plt.ylabel("Number of Hourly Readings")
    plt.xticks(rotation=20)
    plt.legend(title="Pollutant")
    plt.tight_layout()

    plt.savefig(
        FIGURES_DIR / "01_data_availability.png",
        dpi=300
    )

    plt.close()

    return availability

# ==========================================
# 2. DAILY PM2.5 TRENDS
# ==========================================

def analyze_pm25_trends(daily):

    print("\n========== PM2.5 DAILY TRENDS ==========")

    pm25 = daily[
        daily["pollutant"] == "PM2.5"
    ].copy()

    pm25 = pm25.dropna(
        subset=["local_date", "city_daily_mean"]
    )

    print("\nDaily PM2.5 records by city:")
    print(pm25.groupby("city").size())

    plt.figure(figsize=(13, 7))

    sns.lineplot(
        data=pm25,
        x="local_date",
        y="city_daily_mean",
        hue="city",
        marker="o"
    )

    plt.title("Daily PM2.5 Trends Across South Asian Cities")
    plt.xlabel("Date")
    plt.ylabel("Daily Average PM2.5 (µg/m³)")
    plt.xticks(rotation=30)
    plt.legend(title="City")
    plt.tight_layout()

    plt.savefig(
        FIGURES_DIR / "02_daily_pm25_trends.png",
        dpi=300
    )

    plt.close()

    print("\nDaily PM2.5 statistics:")
    print(
        pm25.groupby("city")["city_daily_mean"]
        .agg(["mean", "median", "min", "max"])
        .round(2)
    )


# ==========================================
# 3. POLLUTANT DISTRIBUTIONS
# ==========================================

def analyze_pollutant_distributions(hourly):

    print("\n========== POLLUTANT DISTRIBUTIONS ==========")

    print("\nPollutant statistics:")

    statistics = (
        hourly.groupby(["city", "pollutant"])["value"]
        .agg(
            total_readings="count",
            mean="mean",
            median="median",
            minimum="min",
            maximum="max",
            standard_deviation="std"
        )
        .reset_index()
    )

    print(statistics.round(2).to_string(index=False))

    statistics.to_csv(
        OUTPUT_DIR / "pollutant_statistics.csv",
        index=False
    )

    # Boxplot: showfliers=False makes the main distribution
    # easier to inspect without deleting outliers from the data.
    plt.figure(figsize=(12, 7))

    sns.boxplot(
        data=hourly,
        x="pollutant",
        y="value",
        showfliers=False
    )

    plt.title("Distribution of Hourly Pollutant Measurements")
    plt.xlabel("Pollutant")
    plt.ylabel("Concentration (µg/m³)")
    plt.tight_layout()

    plt.savefig(
        FIGURES_DIR / "03_pollutant_distributions.png",
        dpi=300
    )

    plt.close()

    return statistics


# ==========================================
# 4. DATA QUALITY ANALYSIS
# ==========================================

def analyze_data_quality(hourly):

    print("\n========== DATA QUALITY ANALYSIS ==========")

    if "quality_review_required" not in hourly.columns:
        print("Quality review column not found. Skipping.")
        return

    quality = (
        hourly.groupby("city")
        .agg(
            total_records=("value", "count"),
            records_requiring_review=(
                "quality_review_required",
                "sum"
            )
        )
        .reset_index()
    )

    quality["review_percentage"] = (
        quality["records_requiring_review"]
        / quality["total_records"]
        * 100
    )

    print("\nQuality review summary:")
    print(quality.round(2).to_string(index=False))

    plt.figure(figsize=(11, 6))

    sns.barplot(
        data=quality,
        x="city",
        y="review_percentage"
    )

    plt.title("Percentage of Records Requiring Quality Review")
    plt.xlabel("City")
    plt.ylabel("Records Requiring Review (%)")
    plt.xticks(rotation=20)
    plt.tight_layout()

    plt.savefig(
        FIGURES_DIR / "04_data_quality_by_city.png",
        dpi=300
    )

    plt.close()

    quality.to_csv(
        OUTPUT_DIR / "data_quality_summary.csv",
        index=False
    )


# ==========================================
# 5. WEEKLY PM2.5 COMPARISON
# ==========================================

def analyze_weekly_pm25(weekly):

    print("\n========== WEEKLY PM2.5 COMPARISON ==========")

    pm25 = weekly[
        weekly["pollutant"] == "PM2.5"
    ].copy()

    pm25 = pm25.dropna(
        subset=["week_start", "weekly_mean"]
    )

    print("\nWeekly PM2.5 averages:")
    print(
    pm25[
        [
            "city",
            "week_start",
            "weekly_mean",
            "days_available"
        ]
    ].assign(
        weekly_mean=lambda x: x["weekly_mean"].round(2)
    ).to_string(index=False)
    )

    plt.figure(figsize=(13, 7))

    sns.barplot(
        data=pm25,
        x="city",
        y="weekly_mean",
        hue="week_start"
    )

    plt.title("Weekly Average PM2.5 Across Cities")
    plt.xlabel("City")
    plt.ylabel("Weekly Average PM2.5 (µg/m³)")
    plt.xticks(rotation=20)
    plt.legend(title="Week Starting")
    plt.tight_layout()

    plt.savefig(
        FIGURES_DIR / "05_weekly_pm25_comparison.png",
        dpi=300
    )

    plt.close()


# ==========================================
# MAIN FUNCTION
# ==========================================

def main():

    print("\n==========================================")
    print("       SOUTH ASIAN AIR QUALITY EDA")
    print("==========================================")

    # Create output folders
    FIGURES_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    # Load datasets
    hourly, daily, weekly = load_data()

    # Run analyses
    analyze_data_availability(hourly)

    analyze_pm25_trends(daily)

    statistics = analyze_pollutant_distributions(hourly)

    analyze_data_quality(hourly)

    analyze_weekly_pm25(weekly)

    print("\n========== EDA COMPLETED ==========")

    print("\nGenerated files:")

    for file in sorted(OUTPUT_DIR.glob("*")):
        if file.is_file():
            print(file.name)

    print("\nGenerated charts:")

    for file in sorted(FIGURES_DIR.glob("*.png")):
        print(file.name)

    print("\nAll EDA results saved successfully!")


if __name__ == "__main__":
    main()
