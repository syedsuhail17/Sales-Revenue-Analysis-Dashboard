import streamlit as st
import pandas as pd
import plotly.express as px

# Page Configuration
st.set_page_config(
    page_title="Sales & Revenue Dashboard",
    page_icon="📊",
    layout="wide"
)

# Dashboard Title
st.title("📊 Sales & Revenue Analysis Dashboard")
st.markdown("Analyze sales performance and business revenue.")

# Load Dataset
@st.cache_data
def load_data():
    df = pd.read_csv("sales_data.csv")
    df["Date"] = pd.to_datetime(df["Date"])
    df["Revenue"] = df["Quantity"] * df["Unit_Price"]
    return df

df = load_data()

# Sidebar Filters
st.sidebar.header("🔍 Dashboard Filters")

# Category Filter
categories = st.sidebar.multiselect(
    "Select Category",
    df["Category"].unique(),
    default=df["Category"].unique()
)

# Region Filter
regions = st.sidebar.multiselect(
    "Select Region",
    df["Region"].unique(),
    default=df["Region"].unique()
)

# Product Filter
products = st.sidebar.multiselect(
    "Select Product",
    df["Product"].unique(),
    default=df["Product"].unique()
)

# Apply Filters
filtered_df = df[
    (df["Category"].isin(categories)) &
    (df["Region"].isin(regions)) &
    (df["Product"].isin(products))
]

# KPI Calculations
total_sales = filtered_df["Quantity"].sum()
total_revenue = filtered_df["Revenue"].sum()
total_orders = filtered_df["Order_ID"].nunique()
average_order_value = (
    total_revenue / total_orders if total_orders > 0 else 0
)

# KPI Cards
st.subheader("📈 Business Performance")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Sales", f"{total_sales:,} Units")
col2.metric("Total Revenue", f"₹{total_revenue:,.2f}")
col3.metric("Total Orders", total_orders)
col4.metric("Average Order Value", f"₹{average_order_value:,.2f}")

st.divider()

# Monthly Revenue Trend
st.subheader("📅 Monthly Revenue Trend")

if not filtered_df.empty:

    monthly_revenue = (
        filtered_df.groupby(filtered_df["Date"].dt.strftime("%B"))["Revenue"]
        .sum()
        .reset_index()
    )

    monthly_revenue.columns = ["Month", "Revenue"]

    month_order = [
        "January", "February", "March",
        "April", "May", "June", "July",
        "August", "September", "October",
        "November", "December"
    ]

    monthly_revenue["Month"] = pd.Categorical(
        monthly_revenue["Month"],
        categories=month_order,
        ordered=True
    )

    monthly_revenue = monthly_revenue.sort_values("Month")

    fig1 = px.line(
        monthly_revenue,
        x="Month",
        y="Revenue",
        markers=True,
        title="Monthly Revenue"
    )

    st.plotly_chart(fig1, use_container_width=True)

    # Product and Category Charts
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("🏆 Top Performing Products")

        top_products = (
            filtered_df.groupby("Product")["Revenue"]
            .sum()
            .reset_index()
            .sort_values("Revenue", ascending=False)
        )

        fig2 = px.bar(
            top_products,
            x="Product",
            y="Revenue",
            color="Product",
            title="Revenue by Product"
        )

        st.plotly_chart(fig2, use_container_width=True)

    with col2:
        st.subheader("📦 Sales by Category")

        category_sales = (
            filtered_df.groupby("Category")["Revenue"]
            .sum()
            .reset_index()
        )

        fig3 = px.pie(
            category_sales,
            names="Category",
            values="Revenue",
            title="Category Revenue Distribution"
        )

        st.plotly_chart(fig3, use_container_width=True)

    # Regional Analysis
    st.subheader("🌍 Revenue by Region")

    region_sales = (
        filtered_df.groupby("Region")["Revenue"]
        .sum()
        .reset_index()
    )

    fig4 = px.bar(
        region_sales,
        x="Region",
        y="Revenue",
        color="Region",
        title="Regional Revenue Analysis"
    )

    st.plotly_chart(fig4, use_container_width=True)

    # Sales Data Table
    st.subheader("📋 Detailed Sales Records")

    st.dataframe(
        filtered_df,
        use_container_width=True
    )

else:
    st.warning("No sales records found for the selected filters.")

# Footer
st.divider()
st.markdown(
    "Sales & Revenue Analysis Dashboard | Developed using Python and Streamlit"
)