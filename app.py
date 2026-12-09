# Streamlit dashboard for BLS labor market data
# This file only reads the saved CSV. It does not call the BLS API.
# Run with: python -m streamlit run app.py

import pandas as pd
import plotly.express as px
import streamlit as st
from series import series, group_series

st.set_page_config(page_title="8320 Semester Project", layout="wide")
st.title("Labor Market Dashboard")

# Load the data
data = pd.read_csv("data/bls_data.csv")
data["date"] = pd.to_datetime(data["date"])

# Reshape so that each row is a month and each column is a series
wide = data.pivot(index="date", columns="series_id", values="value")

latest_month = wide.index.max().strftime("%B %Y")
st.write("Source: U.S. Bureau of Labor Statistics. Data through " + latest_month + ".")

# Lets you choose which years to show in the streamlit charts
min_year = int(wide.index.year.min())
max_year = int(wide.index.year.max())
start_year, end_year = st.sidebar.slider("Years to show", min_year, max_year, (max_year - 3, max_year))
selected = wide[(wide.index.year >= start_year) & (wide.index.year <= end_year)]



def show_rate(column, series_id):
    """Show the latest value of a percentage series and how it changed"""
    values = wide[series_id].dropna()
    change = values.iloc[-1] - values.iloc[-2]
    previous_month = values.index[-2].strftime("%b %Y")
    # For unemployment measures, an increase is bad news (shown in red)
    if series_id in ["LNS14000000", "LNS13327709"]:
        color = "inverse"
    else:
        color = "normal"
    column.metric(series[series_id], f"{values.iloc[-1]:.1f}%",
                  f"{change:+.1f} points from {previous_month}", delta_color=color)


def line_chart(series_ids, title, y_label):
    """Make a line chart of one or more series"""
    chart_data = selected[series_ids].rename(columns=series)
    fig = px.line(chart_data, title=title)
    fig.update_layout(xaxis_title="", yaxis_title=y_label, legend_title="",
                      legend_orientation="h")
    st.plotly_chart(fig)


# Headline numbers
st.header("Latest numbers")
col1, col2, col3, col4 = st.columns(4)

jobs = wide["CES0000000001"].dropna()
job_change = jobs.iloc[-1] - jobs.iloc[-2]
col1.metric("Total nonfarm employment", f"{jobs.iloc[-1] / 1000:.1f} million",
            f"{job_change:+,.0f} thousand from prior month")

show_rate(col2, "LNS14000000")
show_rate(col3, "LNS13327709")
show_rate(col4, "LNS11300000")

# Charts, organized into tabs
tab1, tab2, tab3, tab4, tab5 = st.tabs(["Jobs and unemployment", "Unemployment by group",
                                        "Misc labor market", "Import and export prices", "Data"])

with tab1:
    line_chart(["CES0000000001"], "Total nonfarm employment", "Thousands of jobs")

    # Calculate the monthly change before filtering, so the first month has a value
    monthly_change = wide["CES0000000001"].diff().loc[selected.index]
    fig = px.bar(x=monthly_change.index, y=monthly_change.values,
                 title="Monthly change in nonfarm employment")
    fig.update_layout(xaxis_title="", yaxis_title="Thousands of jobs")
    st.plotly_chart(fig)

    line_chart(["LNS14000000"], "Unemployment rate", "Percent")

with tab2:
    chosen = st.multiselect("Groups to compare", group_series,
                            default=group_series[:2], format_func=series.get)
    line_chart(["LNS14000000"] + chosen, "Unemployment rates", "Percent")

with tab3:
    line_chart(["LNS14000000", "LNS13327709"], "Unemployment rate and U-6", "Percent")
    line_chart(["LNS11300000", "LNS11300060"], "Labor force participation", "Percent")
    line_chart(["LNS12300000", "LNS12300060"], "Employment-population ratio", "Percent")
    line_chart(["LNS12032194", "LNS13008636"],
               "Part-time for economic reasons and long-term unemployment",
               "Thousands of people")

with tab4:
    st.write("These indexes measure the prices of imports and exports, not the amount traded. "
             "They are not seasonally adjusted and are usually released later than the jobs data.")
    trade = ["EIUIR", "EIUIQ"]
    line_chart(trade, "Import and export price indexes", "Index")

    # Percent change from the same month one year earlier
    yearly_change = (wide[trade] / wide[trade].shift(12) - 1) * 100
    chart_data = yearly_change.loc[selected.index].rename(columns=series)
    fig = px.line(chart_data, title="Change in prices over the past 12 months")
    fig.update_layout(xaxis_title="", yaxis_title="Percent", legend_title="",
                      legend_orientation="h")
    st.plotly_chart(fig)

with tab5:
    table = selected.rename(columns=series)
    st.dataframe(table)
    st.download_button("Download as CSV", table.to_csv(), "labor_data.csv")
