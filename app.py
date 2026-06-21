"""
Retail Sales Data Analysis & Visualization Dashboard
Run with: streamlit run app.py

Expects 'retail_sales_data.csv' in the same folder (created by the
Retail_Sales_Analysis.ipynb notebook). If it's missing, this app will
generate the same synthetic dataset automatically.
"""

import os
import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Retail Sales Dashboard", layout="wide")


@st.cache_data
def load_data():
    if os.path.exists("retail_sales_data.csv"):
        df = pd.read_csv("retail_sales_data.csv", parse_dates=["Date"])
    else:
        np.random.seed(42)
        n_rows = 3000
        dates = pd.date_range("2024-01-01", "2025-12-31", periods=n_rows)
        regions = ["North", "South", "East", "West"]
        categories = {
            "Electronics": ["Headphones", "Smartphone", "Laptop", "Smartwatch"],
            "Clothing": ["T-Shirt", "Jeans", "Jacket", "Shoes"],
            "Home & Kitchen": ["Mixer", "Cookware Set", "Lamp", "Bedsheet"],
            "Groceries": ["Rice Pack", "Snacks Combo", "Cooking Oil", "Spices Box"],
        }
        rows = []
        for d in dates:
            category = np.random.choice(list(categories.keys()), p=[0.3, 0.3, 0.2, 0.2])
            product = np.random.choice(categories[category])
            region = np.random.choice(regions)
            qty = np.random.randint(1, 10)
            unit_price = {
                "Electronics": np.random.randint(800, 60000),
                "Clothing": np.random.randint(300, 3000),
                "Home & Kitchen": np.random.randint(200, 5000),
                "Groceries": np.random.randint(50, 800),
            }[category]
            revenue = qty * unit_price
            profit = revenue * np.random.uniform(0.05, 0.30)
            rows.append([d, region, category, product, qty, unit_price, revenue, profit])
        df = pd.DataFrame(
            rows,
            columns=["Date", "Region", "Category", "Product", "Quantity",
                     "UnitPrice", "Revenue", "Profit"],
        )

    df = df.drop_duplicates()
    df["UnitPrice"] = df.groupby("Category")["UnitPrice"].transform(
        lambda x: x.fillna(x.median())
    )
    df["Revenue"] = df["Quantity"] * df["UnitPrice"]
    df["Month"] = df["Date"].dt.to_period("M").astype(str)
    return df


df = load_data()

st.title("📊 Retail Sales Data Analysis & Visualization Dashboard")
st.caption("Interactive dashboard built with Python, Pandas, and Plotly")

# ---- Sidebar filters ----
st.sidebar.header("Filters")
date_range = st.sidebar.date_input(
    "Date range",
    [df["Date"].min().date(), df["Date"].max().date()],
)
categories_sel = st.sidebar.multiselect(
    "Category", options=sorted(df["Category"].unique()), default=sorted(df["Category"].unique())
)
regions_sel = st.sidebar.multiselect(
    "Region", options=sorted(df["Region"].unique()), default=sorted(df["Region"].unique())
)

mask = (
    (df["Date"].dt.date >= date_range[0])
    & (df["Date"].dt.date <= date_range[1])
    & (df["Category"].isin(categories_sel))
    & (df["Region"].isin(regions_sel))
)
fdf = df[mask]

# ---- KPI row ----
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Revenue", f"₹{fdf['Revenue'].sum():,.0f}")
col2.metric("Total Profit", f"₹{fdf['Profit'].sum():,.0f}")
col3.metric("Orders", f"{len(fdf):,}")
col4.metric("Avg Order Value", f"₹{fdf['Revenue'].mean():,.0f}" if len(fdf) else "₹0")

st.divider()

# ---- Charts ----
left, right = st.columns(2)

with left:
    monthly = fdf.groupby("Month")["Revenue"].sum().reset_index()
    fig = px.line(monthly, x="Month", y="Revenue", markers=True, title="Monthly Revenue Trend")
    fig.update_layout(xaxis_tickangle=-45)
    st.plotly_chart(fig, use_container_width=True)

with right:
    cat_sales = fdf.groupby("Category")["Revenue"].sum().sort_values(ascending=False)
    fig = px.bar(cat_sales, x=cat_sales.index, y=cat_sales.values,
                 title="Revenue by Category", labels={"x": "Category", "y": "Revenue"},
                 color=cat_sales.index)
    st.plotly_chart(fig, use_container_width=True)

left2, right2 = st.columns(2)

with left2:
    region_sales = fdf.groupby("Region")["Revenue"].sum()
    fig = px.pie(values=region_sales.values, names=region_sales.index,
                 title="Revenue Share by Region", hole=0.4)
    st.plotly_chart(fig, use_container_width=True)

with right2:
    top_products = fdf.groupby("Product")["Revenue"].sum().sort_values(ascending=False).head(10)
    fig = px.bar(top_products, x=top_products.values, y=top_products.index, orientation="h",
                 title="Top 10 Products by Revenue", labels={"x": "Revenue", "y": "Product"})
    fig.update_layout(yaxis={"categoryorder": "total ascending"})
    st.plotly_chart(fig, use_container_width=True)

st.divider()
st.subheader("Raw Data")
st.dataframe(fdf, use_container_width=True)
