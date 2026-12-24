# 🌍 South Asian Air Quality Data Pipeline

### An End-to-End Data Engineering & Analytics Project

[![Live Dashboard](https://img.shields.io/badge/Live%20Dashboard-Streamlit-red?logo=streamlit)](https://gg8jxpgcdmmy4wzuibrts3.streamlit.app/)
[![Python](https://img.shields.io/badge/Python-3.11-blue?logo=python)](https://www.python.org/)
[![Data Source](https://img.shields.io/badge/Data-OpenAQ-green)](https://openaq.org/)
[![Automation](https://img.shields.io/badge/Automation-GitHub%20Actions-black?logo=githubactions)](https://github.com/features/actions)

**A fully automated data pipeline that collects, cleans, validates, transforms, and analyzes air quality measurements across five major South Asian cities.**

🔗 **Live Dashboard:** https://gg8jxpgcdmmy4wzuibrts3.streamlit.app/

🔗 **GitHub Repository:** https://github.com/SyedaFatima1016/south-asian-air-quality-pipeline-

---

## 📌 Project Overview

Air pollution is a major environmental challenge across South Asia. This project aims to build a data-driven monitoring system that collects and analyzes air quality measurements across five cities:

- Karachi, Pakistan
- Lahore, Pakistan
- Delhi, India
- Dhaka, Bangladesh
- Kathmandu, Nepal

Using the OpenAQ API v3, the pipeline collects hourly measurements for four pollutants:

- PM2.5 — Fine particulate matter
- PM10 — Coarse particulate matter
- NO2 — Nitrogen dioxide
- O3 — Ozone

The collected data is processed through a multi-stage Python pipeline, transformed into analytical datasets, and presented through an interactive Streamlit dashboard.

The pipeline is automated using GitHub Actions to refresh the dashboard datasets daily.

## 🎯 Project Objectives

- Collect hourly air quality data from multiple South Asian cities.
- Build a reusable and automated data ingestion pipeline.
- Clean, validate, and standardize raw measurements.
- Identify missing values, duplicate records, coverage gaps, and potential outliers.
- Generate daily and weekly air quality summaries.
- Compare pollutant trends across cities.
- Develop an interactive dashboard for data exploration.
- Automate daily pipeline execution using GitHub Actions.

## 🏗️ System Architecture

```mermaid
flowchart TD
    A["OpenAQ API v3"] --> B["GitHub Actions Scheduler"]
    B --> C["Hourly Data Ingestion"]
    C --> D["Raw JSON Responses"]
    D --> E["Flatten & Enrich Data"]
    E --> F["Data Validation"]
    F --> G["Deduplication"]
    G --> H["Quality Indicators"]
    H --> I["Clean Hourly Dataset"]
    I --> J["Daily Aggregation"]
    J --> K["Weekly Aggregation"]
    H --> L["Exploratory Data Analysis"]
    I --> M["Dashboard Datasets"]
    K --> M
    J --> M
    L --> N["Reports & Visualizations"]
    M --> O["GitHub Repository"]
    N --> O
    O --> P["Streamlit Community Cloud"]
    P --> Q["Interactive Dashboard"]
```

### Pipeline Workflow

| Stage | Description |
|---|---|
| Data Ingestion | Fetch hourly measurements using OpenAQ API v3 |
| Raw Storage | Save original API responses in JSON format |
| Flattening | Extract measurements and enrich them with sensor metadata |
| Validation | Check missing values, duplicates, timestamps, and coverage |
| Cleaning | Remove duplicate measurements |
| Quality Checks | Flag low-coverage readings and potential IQR outliers |
| Daily Aggregation | Generate sensor-level and city-level daily averages |
| Weekly Aggregation | Calculate weekly statistical summaries |
| EDA | Analyze distributions, trends, availability, and data quality |
| Visualization | Display results through an interactive dashboard |

## 📊 Dashboard Features

The dashboard is built using Streamlit and Plotly.

### Overview
- Total hourly measurements
- Number of cities, pollutants, and sensors
- Data availability by city and pollutant
- City-level pollutant comparisons
- Latest available daily measurements

### Pollution Trends
- Daily pollutant concentration trends
- City-wise comparisons
- Weekly pollutant averages
- Interactive date and pollutant filters

### Data Quality & Records
- Records requiring quality review
- City-wise quality indicators
- Measurement-level data exploration
- Downloadable CSV datasets

### Dashboard Preview

<!-- Add actual dashboard screenshots inside the assets folder -->

#### Dashboard Overview
![Dashboard Overview](assets/dashboard-overview.png)

#### Pollution Trends
![Pollution Trends](assets/pollution-trends.png)

#### Data Quality Monitoring
![Data Quality](assets/data-quality.png)

## 🔎 Exploratory Data Analysis & Key Findings

The latest generated pollutant statistics provide the following snapshot of the collected measurements.

### PM2.5 City Comparison

| City | Mean PM2.5 (µg/m³) | Readings |
|---|---:|---:|
| Lahore | 263.40 | 718 |
| Dhaka | 166.85 | 7,232 |
| Delhi | 149.32 | 4,961 |
| Karachi | 103.26 | 5,381 |
| Kathmandu | 84.73 | 5,570 |

### Key Observations

1. Lahore recorded the highest mean PM2.5 concentration in this dataset snapshot, although its measurement count was considerably lower than the other cities.
2. Dhaka and Delhi also showed elevated average PM2.5 concentrations.
3. Kathmandu recorded the lowest mean PM2.5 among the five cities in this particular dataset.
4. Delhi has measurements across all four monitored pollutants, while the other cities currently have primarily PM2.5 coverage.
5. Sensor availability and measurement coverage vary significantly between cities.

**Important:** These are descriptive results from the available sensor readings, not definitive city-wide pollution rankings. Sensor coverage, measurement counts, and monitoring locations differ between cities.

### Data Quality Findings

The latest quality report shows the following percentages of records requiring review:

| City | Records Requiring Review |
|---|---:|
| Lahore | 27.44% |
| Delhi | 22.60% |
| Dhaka | 4.83% |
| Karachi | 0.43% |
| Kathmandu | 0.04% |

Quality review flags indicate low sensor coverage or potential statistical outliers. They do not automatically mean that a measurement is incorrect.

## 🧪 Data Quality Methodology

The pipeline applies several quality checks:

- Missing-value detection
- Duplicate measurement detection
- Numeric-value validation
- Negative and zero-value checks
- Timestamp validation
- Measurement interval and gap analysis
- Sensor coverage checks
- IQR-based outlier detection

Potential outliers are flagged rather than automatically deleted because extreme pollution measurements may represent genuine environmental events.

Daily averages are calculated using eligible measurements, with low-coverage readings excluded from the daily mean calculation.

City-level daily averages use the mean of contributing sensor-level daily averages.

## ⚙️ Automated Pipeline

The project uses GitHub Actions to execute the pipeline automatically.

**Schedule:** Daily at 02:00 UTC (07:00 Pakistan Standard Time).

**Manual execution:** Available through GitHub Actions workflow dispatch.

The automated workflow:

1. Installs Python dependencies.
2. Fetches the latest 30-day measurement window.
3. Flattens raw JSON responses.
4. Validates and cleans measurements.
5. Adds quality indicators.
6. Generates daily and weekly aggregations.
7. Runs exploratory analysis.
8. Commits refreshed dashboard datasets and reports to GitHub.

The raw JSON files are generated during each workflow execution, while the processed dashboard datasets and reports are persisted in the repository.

## 🛠️ Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| API Integration | OpenAQ API v3, Requests |
| Data Processing | Pandas, NumPy |
| Storage Formats | JSON, CSV, Parquet |
| Data Analysis | Pandas, NumPy |
| Visualization | Plotly, Matplotlib, Seaborn |
| Dashboard | Streamlit |
| Automation | GitHub Actions |
| Version Control | Git, GitHub |
| Deployment | Streamlit Community Cloud |

## 📁 Project Structure

```text
south-asian-air-quality-pipeline/
│
├── .github/
│   └── workflows/
│       └── daily_pipeline.yml
│
├── config/
│   └── cities.py
│
├── data/
│   ├── raw/
│   ├── processed/
│   ├── aggregated/
│   └── reference/
│
├── notebooks/
│
├── reports/
│   ├── figures/
│   ├── pollutant_statistics.csv
│   └── data_quality_summary.csv
│
├── src/
│   ├── ingestion/
│   ├── cleaning/
│   ├── transformation/
│   └── analysis/
│
├── tests/
│
├── assets/
│
├── app.py
├── main.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## 🚀 Run Locally

### 1. Clone the repository

```bash
git clone https://github.com/SyedaFatima1016/south-asian-air-quality-pipeline-.git

cd south-asian-air-quality-pipeline-
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it:

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure the API key

Create a `.env` file in the project root:

```env
OPENAQ_API_KEY=your_openaq_api_key
```

Never commit your actual API key to GitHub.

### 5. Run the dashboard

```bash
streamlit run app.py
```

The dashboard will open locally at:

`http://localhost:8501`

### 6. Run the ingestion pipeline

```bash
python -m src.ingestion.fetch_all_measurements
```

You can then run the cleaning, transformation, and analysis modules individually as documented in the workflow.

## 📈 Future Improvements

- Expand monitoring to additional South Asian cities.
- Increase active sensor coverage for all four pollutants.
- Add predictive modeling for future pollution trends.
- Introduce anomaly detection for unusual pollution events.
- Improve automated testing with Pytest.
- Add long-term historical storage beyond the rolling 30-day window.
- Add more detailed geographical and seasonal analysis.

## 📚 Data Source

Air quality measurements are collected using:

**OpenAQ API v3**

https://openaq.org/

The measurements are sourced from monitoring stations represented in the OpenAQ platform. Data availability depends on the contributing sensors and their reporting activity.

## 👩‍💻 Author

**Syeda Fatima**

BS Data Science — NED University of Engineering & Technology

GitHub: https://github.com/SyedaFatima1016

---

⭐ If you find this project interesting, feel free to explore the repository and interactive dashboard!

**Explore the live project:** https://gg8jxpgcdmmy4wzuibrts3.streamlit.app/
