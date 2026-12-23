from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

# =====================================================
# 1. PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="South Asian Air Quality Monitor",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded",
)


# =====================================================
# 2. COLOUR PALETTE
# =====================================================

COLORS = {
    "background": "#070D17",
    "surface": "#0E1726",
    "surface_light": "#162236",
    "border": "#22334D",
    "text": "#F1F5F9",
    "muted": "#C9D0DA",
    "teal": "#2DD4BF",
    "blue": "#60A5FA",
    "cyan": "#11A7BE",
    "amber": "#FBBF24",
    "coral": "#FB7185",
    "purple": "#A78BFA",
}

CITY_COLORS = {
    "Karachi": "#25704A",
    "Lahore": "#FBBF24",
    "Delhi": "#60A5FA",
    "Dhaka": "#FB7185",
    "Kathmandu": "#A78BFA",
}

POLLUTANT_COLORS = {
    "PM2.5": "#2DD4BF",
    "PM10": "#215EAA",
    "NO2": "#FBBF24",
    "O3": "#A78BFA",
}


# =====================================================
# 3. CUSTOM CSS
# =====================================================

st.markdown(
    """
    <style>
        /* App background with subtle radial ambient glow */
        .stApp {
            background:
                radial-gradient(circle at 12% 0%, rgba(45, 212, 191, 0.08), transparent 36%),
                radial-gradient(circle at 88% 8%, rgba(96, 165, 250, 0.07), transparent 38%),
                #070D17;
            color: #F1F5F9;
        }

        /* Keep Streamlit header unobtrusive without overlapping hero */
        [data-testid="stHeader"] {
            background: rgba(7, 13, 23, 0.72);
            backdrop-filter: blur(8px);
            height: 2.75rem;
            border-bottom: 1px solid rgba(34, 51, 77, 0.45);
        }

        .block-container {
            padding-top: 3.1rem;
            padding-bottom: 3rem;
            max-width: 1480px;
        }

        /* Sidebar */
        [data-testid="stSidebar"] {
            background-color: #0B1320;
            border-right: 1px solid #1E2F47;
        }

        [data-testid="stSidebar"] > div:first-child {
            padding-top: 0.65rem;
        }

        [data-testid="stSidebarContent"] {
            padding-top: 0;
        }

        /* Typography */
        h1, h2, h3 {
            color: #F1F5F9 !important;
            letter-spacing: -0.02em;
        }

        p, label, span {
            color: #CBD5E1;
        }

        /* Hero banner matching reference hierarchy */
        .dashboard-header {
            position: relative;
            background: linear-gradient(
                135deg,
                #0D1829 0%,
                #0F2335 55%,
                #0C1828 100%
            );
            border: 1px solid #223852;
            border-radius: 16px;
            padding: 28px 32px;
            margin-bottom: 26px;
            box-shadow: 0 18px 40px -24px rgba(0, 0, 0, 0.75);
        }

        .header-tag {
            display: inline-flex;
            align-items: center;
            gap: 6px;
            background: rgba(16, 185, 129, 0.14);
            color: #6EE7B7;
            border: 1px solid rgba(52, 211, 153, 0.35);
            border-radius: 999px;
            padding: 4px 12px;
            font-size: 0.7rem;
            font-weight: 700;
            letter-spacing: 0.08em;
            text-transform: uppercase;
            margin-bottom: 14px;
        }

        .hero-title-row {
            display: flex;
            align-items: center;
            gap: 12px;
            margin-bottom: 8px;
        }

        .hero-globe {
            font-size: 2rem;
            line-height: 1;
        }

        .dashboard-header h1 {
            font-size: 2.15rem;
            font-weight: 750;
            margin: 0;
        }

        .dashboard-header p {
            color: #9FB0C3;
            font-size: 0.98rem;
            margin: 0;
        }

        .section-subtitle {
            color: #94A3B8;
            font-size: 0.9rem;
            margin-top: -6px;
            margin-bottom: 18px;
        }

        /* Inputs & pills */
        div[data-baseweb="select"] > div {
            background-color: #132033;
            border: 1px solid #293E5A;
            border-radius: 10px;
        }

        div[data-baseweb="tag"] {
            background: rgba(45, 212, 191, 0.14);
            border: 1px solid rgba(45, 212, 191, 0.45);
            border-radius: 7px;
        }

        div[data-baseweb="tag"] span {
            color: #CCFBF1;
        }

        div[data-testid="stDateInput"] input {
            background-color: #132033;
            color: #F8FAFC;
            border: 1px solid #293E5A;
            border-radius: 9px;
        }

        /* Metric cards */
        div[data-testid="stMetric"] {
            background: linear-gradient(160deg, #101C2E 0%, #0B1320 100%);
            border: 1px solid #22354E;
            border-radius: 14px;
            padding: 18px 20px;
            min-height: 118px;
            transition: transform 0.18s ease, border-color 0.18s ease;
        }

        div[data-testid="stMetric"]:hover {
            transform: translateY(-2px);
            border-color: rgba(45, 212, 191, 0.55);
        }

        div[data-testid="stMetricLabel"] {
            color: #94A3B8;
            font-size: 0.84rem;
        }

        div[data-testid="stMetricValue"] {
            color: #F1F5F9;
            font-size: 1.85rem;
            font-weight: 700;
        }

        /* Tabs */
        button[data-baseweb="tab"] {
            color: #94A3B8;
            font-weight: 600;
            padding: 10px 18px;
        }

        button[data-baseweb="tab"][aria-selected="true"] {
            color: #2DD4BF;
            border-bottom-color: #2DD4BF;
        }

        /* Download buttons */
        .stDownloadButton button {
            background: linear-gradient(135deg, #113C4A, #0E293B);
            color: #CCFBF1;
            border: 1px solid rgba(45, 212, 191, 0.5);
            border-radius: 10px;
            padding: 10px 18px;
            font-weight: 600;
            transition: all 0.18s ease;
        }

        .stDownloadButton button:hover {
            background: linear-gradient(135deg, #0F766E, #155E75);
            color: #FFFFFF;
            border-color: #5EEAD4;
            transform: translateY(-1px);
        }

        /* Dataframes & dividers */
        div[data-testid="stDataFrame"] {
            border: 1px solid #22334D;
            border-radius: 12px;
            overflow: hidden;
        }

        hr {
            border-color: #1E2E46;
            margin-top: 1.6rem;
            margin-bottom: 1.6rem;
        }

        .dashboard-footer {
            text-align: center;
            color: #64748B;
            font-size: 0.8rem;
            padding: 24px 0 10px 0;
        }
    </style>
    """,
    unsafe_allow_html=True,
)


# =====================================================
# 4. PROJECT PATHS
# =====================================================

PROJECT_ROOT = Path(__file__).resolve().parent
HOURLY_FILE = PROJECT_ROOT / "data" / "processed" / "hourly_measurements_quality_checked.csv"
DAILY_FILE = PROJECT_ROOT / "data" / "aggregated" / "daily_city_averages.csv"
WEEKLY_FILE = PROJECT_ROOT / "data" / "aggregated" / "weekly_city_averages.csv"


# =====================================================
# 5. LOAD DATA
# =====================================================

@st.cache_data
def load_data():
    hourly = pd.read_csv(HOURLY_FILE)
    daily = pd.read_csv(DAILY_FILE)
    weekly = pd.read_csv(WEEKLY_FILE)

    daily["local_date"] = pd.to_datetime(daily["local_date"], errors="coerce")
    weekly["week_start"] = pd.to_datetime(weekly["week_start"], errors="coerce")
    weekly["week_end_date"] = pd.to_datetime(weekly["week_end"], errors="coerce")
    hourly["local_date"] = pd.to_datetime(
        hourly["datetime_from_local"].astype(str).str[:10],
        errors="coerce",
    )

    hourly["value"] = pd.to_numeric(hourly["value"], errors="coerce")
    daily["city_daily_mean"] = pd.to_numeric(daily["city_daily_mean"], errors="coerce")
    weekly["weekly_mean"] = pd.to_numeric(weekly["weekly_mean"], errors="coerce")

    if "quality_review_required" in hourly.columns:
        hourly["quality_review_required"] = (
            hourly["quality_review_required"]
            .astype(str)
            .str.lower()
            .isin(["true", "1", "yes"])
        )

    return hourly, daily, weekly


def style_chart(fig, title: str | None = None, legend_horizontal: bool = False):
    fig.update_layout(
        title=title,
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font_color=COLORS["text"],
        margin=dict(l=16, r=16, t=48 if title else 28, b=16),
        xaxis=dict(gridcolor="rgba(148, 163, 184, 0.10)", zeroline=False),
        yaxis=dict(gridcolor="rgba(148, 163, 184, 0.12)", zeroline=False),
    )
    if legend_horizontal:
        fig.update_layout(
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="right",
                x=1,
                bgcolor="rgba(0,0,0,0)",
            )
        )
    return fig


# =====================================================
# 6. LOAD FILE CHECK
# =====================================================

required_files = [HOURLY_FILE, DAILY_FILE, WEEKLY_FILE]
missing_files = [f for f in required_files if not f.exists()]

if missing_files:
    st.error("Required dataset files are missing.")
    for file in missing_files:
        st.write(str(file))
    st.stop()

hourly, daily, weekly = load_data()


# =====================================================
# 7. SIDEBAR FILTERS
# =====================================================

st.sidebar.markdown("## ⚙️ Dashboard Controls")
st.sidebar.caption("Customize the data displayed across the dashboard.")

cities = sorted(hourly["city"].dropna().unique().tolist())
pollutants = sorted(hourly["pollutant"].dropna().unique().tolist())

st.sidebar.markdown("### Locations")
selected_cities = st.sidebar.multiselect("Choose cities", options=cities, default=cities)

st.sidebar.markdown("### Pollutants")
selected_pollutants = st.sidebar.multiselect(
    "Choose pollutants", options=pollutants, default=pollutants
)

available_dates = daily["local_date"].dropna()
if available_dates.empty:
    st.error("No valid daily dates are available.")
    st.stop()

min_date = available_dates.min().date()
max_date = available_dates.max().date()

st.sidebar.markdown("### Time Period")
selected_dates = st.sidebar.date_input(
    "Choose date range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
    format="DD/MM/YYYY",
)

if len(selected_dates) != 2:
    st.info("Please select both a start date and an end date.")
    st.stop()

start_date, end_date = selected_dates
if start_date > end_date:
    st.error("Start date cannot be after end date.")
    st.stop()

st.sidebar.divider()
st.sidebar.markdown(
    """
    **Data source** · OpenAQ API v3

    **Cities** · Karachi · Lahore · Delhi · Dhaka · Kathmandu

    **Unit** · µg/m³
    """
)


# =====================================================
# 8. FILTER DATA
# =====================================================

filtered_hourly = hourly[
    hourly["city"].isin(selected_cities)
    & hourly["pollutant"].isin(selected_pollutants)
    & (hourly["local_date"].dt.date >= start_date)
    & (hourly["local_date"].dt.date <= end_date)
].copy()

filtered_daily = daily[
    daily["city"].isin(selected_cities)
    & daily["pollutant"].isin(selected_pollutants)
    & (daily["local_date"].dt.date >= start_date)
    & (daily["local_date"].dt.date <= end_date)
].copy()

filtered_weekly = weekly[
    weekly["city"].isin(selected_cities)
    & weekly["pollutant"].isin(selected_pollutants)
    & (weekly["week_start"].dt.date <= end_date)
    & (weekly["week_end_date"].dt.date >= start_date)
].copy()

if filtered_hourly.empty:
    st.warning("No measurements match your selected filters. Adjust cities, pollutants, or dates.")
    st.stop()


# =====================================================
# 9. HERO HEADER & OVERVIEW METRICS
# =====================================================

cities_summary = ", ".join(selected_cities) if selected_cities else "selected cities"
st.markdown(
    f"""
    <div class="dashboard-header">
        <div class="header-tag">Environmental Intelligence</div>
        <div class="hero-title-row">
            <span class="hero-globe">🌍</span>
            <h1>South Asian Air Quality Monitor</h1>
        </div>
        <p>Monitoring pollution patterns across {cities_summary} ({start_date:%d %b %Y} – {end_date:%d %b %Y}).</p>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown("## Air Quality Overview")
st.markdown(
    '<p class="section-subtitle">A snapshot of the selected monitoring data.</p>',
    unsafe_allow_html=True,
)

total_readings = len(filtered_hourly)
total_cities = filtered_hourly["city"].nunique()
total_pollutants = filtered_hourly["pollutant"].nunique()
total_sensors = filtered_hourly["sensor_id"].nunique()
review_count = (
    int(filtered_hourly["quality_review_required"].sum())
    if "quality_review_required" in filtered_hourly.columns
    else 0
)
review_percentage = (review_count / total_readings * 100) if total_readings else 0

m1, m2, m3, m4, m5 = st.columns(5)
m1.metric("Hourly Readings", f"{total_readings:,}")
m2.metric("Cities", total_cities)
m3.metric("Pollutants", total_pollutants)
m4.metric("Active Sensors", total_sensors)
m5.metric("Review Required", f"{review_percentage:.1f}%")

st.divider()


# =====================================================
# 10. TABS
# =====================================================

overview_tab, trends_tab, quality_tab = st.tabs(
    ["📊 Overview", "📈 Pollution Trends", "🔎 Data Quality & Records"]
)


# =====================================================
# 11. OVERVIEW TAB
# =====================================================

with overview_tab:
    st.markdown("### Data Availability")
    st.markdown(
        '<p class="section-subtitle">Measurements available for each city and pollutant.</p>',
        unsafe_allow_html=True,
    )

    availability = (
        filtered_hourly.groupby(["city", "pollutant"]).size().reset_index(name="readings")
    )
    coverage_chart = px.bar(
        availability,
        x="city",
        y="readings",
        color="pollutant",
        barmode="group",
        color_discrete_map=POLLUTANT_COLORS,
        template="plotly_dark",
        labels={"city": "City", "readings": "Hourly Readings", "pollutant": "Pollutant"},
    )
    coverage_chart.update_traces(marker_line_width=0, marker_cornerradius=6)
    style_chart(coverage_chart, legend_horizontal=True)
    st.plotly_chart(coverage_chart, use_container_width=True)

    st.divider()
    st.markdown("### City Comparison")
    comparison_pollutant = st.selectbox(
        "Choose a pollutant to compare",
        options=selected_pollutants,
        key="overview_comparison_pollutant",
    )
    comparison_data = filtered_daily[filtered_daily["pollutant"] == comparison_pollutant].copy()

    if not comparison_data.empty:
        comparison = (
            comparison_data.groupby("city")["city_daily_mean"]
            .mean()
            .reset_index(name="average_concentration")
            .sort_values("average_concentration", ascending=False)
        )
        comparison_chart = px.bar(
            comparison,
            x="city",
            y="average_concentration",
            color="city",
            color_discrete_map=CITY_COLORS,
            template="plotly_dark",
            labels={"city": "City", "average_concentration": "Concentration (µg/m³)"},
        )
        comparison_chart.update_layout(showlegend=False)
        comparison_chart.update_traces(marker_line_width=0, marker_cornerradius=6)
        style_chart(comparison_chart, title=f"Average Daily {comparison_pollutant} by City")
        st.plotly_chart(comparison_chart, use_container_width=True)
        st.caption(
            "Comparison uses the mean of available daily city averages within the selected date range."
        )
    else:
        st.info(f"No {comparison_pollutant} daily measurements are available for the selected filters.")

    st.divider()
    st.markdown("### Latest Available Daily Measurements")
    if not filtered_daily.empty:
        latest_date = filtered_daily["local_date"].max()
        latest_data = filtered_daily[filtered_daily["local_date"] == latest_date]
        st.caption(f"Showing available readings for {latest_date:%d %B %Y}")
        st.dataframe(
            latest_data[
                [
                    "city",
                    "pollutant",
                    "city_daily_mean",
                    "sensors_contributing",
                    "total_valid_hourly_readings",
                ]
            ].round(2),
            use_container_width=True,
            hide_index=True,
        )


# =====================================================
# 12. TRENDS TAB
# =====================================================

with trends_tab:
    st.markdown("### Explore Pollution Trends")
    st.markdown(
        '<p class="section-subtitle">Daily and weekly changes in pollutant concentrations.</p>',
        unsafe_allow_html=True,
    )

    trend_pollutant = st.selectbox(
        "Select pollutant for trend analysis",
        options=selected_pollutants,
        key="trend_pollutant",
    )
    trend_data = filtered_daily[filtered_daily["pollutant"] == trend_pollutant].copy()

    if not trend_data.empty:
        trend_chart = px.line(
            trend_data,
            x="local_date",
            y="city_daily_mean",
            color="city",
            markers=True,
            color_discrete_map=CITY_COLORS,
            template="plotly_dark",
            labels={
                "local_date": "Date",
                "city_daily_mean": "Daily Mean (µg/m³)",
                "city": "City",
            },
            hover_data=["sensors_contributing"],
        )
        trend_chart.update_traces(line=dict(width=2.8), marker=dict(size=7))
        trend_chart.update_layout(hovermode="x unified")
        style_chart(trend_chart, title=f"Daily {trend_pollutant} Concentration", legend_horizontal=True)
        st.plotly_chart(trend_chart, use_container_width=True)
    else:
        st.info("No daily trend data available.")

    st.divider()
    st.markdown("### Weekly Averages")
    weekly_data = filtered_weekly[filtered_weekly["pollutant"] == trend_pollutant].copy()

    if not weekly_data.empty:
        weekly_data["week_label"] = weekly_data["week_start"].dt.strftime("%d %b")
        weekly_chart = px.bar(
            weekly_data,
            x="city",
            y="weekly_mean",
            color="week_label",
            barmode="group",
            color_discrete_sequence=[
                COLORS["teal"],
                COLORS["blue"],
                COLORS["amber"],
                COLORS["purple"],
                COLORS["coral"],
            ],
            template="plotly_dark",
            labels={"city": "City", "weekly_mean": "Weekly Mean (µg/m³)", "week_label": "Week"},
            hover_data=["days_available"],
        )
        weekly_chart.update_traces(marker_line_width=0, marker_cornerradius=6)
        style_chart(weekly_chart, title=f"Weekly {trend_pollutant} Averages", legend_horizontal=True)
        st.plotly_chart(weekly_chart, use_container_width=True)

        st.dataframe(
            weekly_data[
                [
                    "city",
                    "week_start",
                    "weekly_mean",
                    "days_available",
                    "average_sensors_contributing",
                ]
            ].round({"weekly_mean": 2, "average_sensors_contributing": 2}),
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.info("No weekly data available for this selection.")


# =====================================================
# 13. DATA QUALITY TAB
# =====================================================

with quality_tab:
    st.markdown("### Data Quality Monitoring")
    st.markdown(
        '<p class="section-subtitle">Monitor readings that require additional quality review.</p>',
        unsafe_allow_html=True,
    )

    if "quality_review_required" in filtered_hourly.columns:
        quality = (
            filtered_hourly.groupby("city")
            .agg(
                total_records=("value", "count"),
                records_requiring_review=("quality_review_required", "sum"),
            )
            .reset_index()
        )
        quality["review_percentage"] = (
            quality["records_requiring_review"] / quality["total_records"] * 100
        )

        quality_chart = px.bar(
            quality,
            x="city",
            y="review_percentage",
            color="city",
            color_discrete_map=CITY_COLORS,
            template="plotly_dark",
            labels={"city": "City", "review_percentage": "Review Required (%)"},
            hover_data=["total_records", "records_requiring_review"],
        )
        quality_chart.update_layout(showlegend=False)
        quality_chart.update_traces(marker_line_width=0, marker_cornerradius=6)
        style_chart(quality_chart, title="Records Requiring Review by City")
        st.plotly_chart(quality_chart, use_container_width=True)

        st.dataframe(quality.round(2), use_container_width=True, hide_index=True)
        st.caption(
            "A quality-review flag indicates low coverage or a potential IQR outlier."
        )
    else:
        st.info("Quality indicators are unavailable.")

    st.divider()
    st.markdown("### Measurement Records")
    display_columns = [
        "city",
        "country",
        "pollutant",
        "value",
        "unit",
        "datetime_from_local",
        "sensor_id",
        "coverage_percent",
        "quality_review_required",
    ]
    available_columns = [c for c in display_columns if c in filtered_hourly.columns]
    st.dataframe(filtered_hourly[available_columns], use_container_width=True, hide_index=True)


# =====================================================
# 14. DOWNLOAD SECTION
# =====================================================

st.divider()
st.markdown("## Export Your Data")
st.markdown(
    '<p class="section-subtitle">Download the datasets using your selected filters.</p>',
    unsafe_allow_html=True,
)

d1, d2, d3 = st.columns(3)
with d1:
    st.download_button(
        "↓ Hourly CSV",
        data=filtered_hourly.to_csv(index=False).encode("utf-8"),
        file_name="south_asia_hourly_data.csv",
        mime="text/csv",
        use_container_width=True,
    )
with d2:
    st.download_button(
        "↓ Daily CSV",
        data=filtered_daily.to_csv(index=False).encode("utf-8"),
        file_name="south_asia_daily_data.csv",
        mime="text/csv",
        use_container_width=True,
    )
with d3:
    st.download_button(
        "↓ Weekly CSV",
        data=filtered_weekly.to_csv(index=False).encode("utf-8"),
        file_name="south_asia_weekly_data.csv",
        mime="text/csv",
        use_container_width=True,
    )


# =====================================================
# 15. FOOTER
# =====================================================

st.markdown(
    """
    <div class="dashboard-footer">
        SOUTH ASIAN AIR QUALITY MONITOR<br>
        Built with Python · Pandas · Streamlit · Plotly<br>
        Data source: OpenAQ API v3
    </div>
    """,
    unsafe_allow_html=True,
)