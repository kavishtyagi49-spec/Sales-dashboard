import streamlit as st
import pandas as pd
import plotly.express as px

# ---------------- PAGE SETTINGS ----------------

st.set_page_config(
    page_title="Superstore Sales Dashboard",
    page_icon="📊",
    layout="wide"
)

# ---------------- CUSTOM DESIGN ----------------

st.markdown("""
<style>
.stApp {
    background-color: #f4f7fb;
}
[data-testid="stSidebar"] {
    background-color: #14213d;
}
[data-testid="stSidebar"] * {
    color: white !important;
}
h1 {
    color: #14213d;
}
h2, h3 {
    color: #14213d;
}
div[data-testid="stMetric"] {
    background-color: white;
    padding: 20px;
    border-radius: 12px;
    border: 1px solid #e1e7ef;
}
</style>
""", unsafe_allow_html=True)

# ---------------- LOAD DATA ----------------

@st.cache_data
def load_data():
    data = pd.read_csv(
        "dataset/Sample - Superstore.csv",
        encoding="latin1"
    )

    data["Order Date"] = pd.to_datetime(
        data["Order Date"], format="%m/%d/%Y"
    )

    data["Ship Date"] = pd.to_datetime(
        data["Ship Date"], format="%m/%d/%Y"
    )

    return data


df = load_data()

# ---------------- TITLE ----------------

st.title("📊 Superstore Sales Dashboard")
st.caption("Business Performance | Sales | Profit | Products")

st.divider()

# ---------------- SIDEBAR FILTERS ----------------

st.sidebar.title("Dashboard Filters")

regions = st.sidebar.multiselect(
    "Select Region",
    options=sorted(df["Region"].unique()),
    default=sorted(df["Region"].unique())
)

categories = st.sidebar.multiselect(
    "Select Category",
    options=sorted(df["Category"].unique()),
    default=sorted(df["Category"].unique())
)

min_date = df["Order Date"].min().date()
max_date = df["Order Date"].max().date()

date_range = st.sidebar.date_input(
    "Select Order Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

# ---------------- FILTER DATA ----------------

filtered_df = df[
    (df["Region"].isin(regions)) &
    (df["Category"].isin(categories))
].copy()

if len(date_range) == 2:
    start_date, end_date = date_range

    filtered_df = filtered_df[
        (filtered_df["Order Date"].dt.date >= start_date) &
        (filtered_df["Order Date"].dt.date <= end_date)
    ]

# ---------------- KPI CARDS ----------------

st.subheader("Business Overview")

total_sales = filtered_df["Sales"].sum()
total_profit = filtered_df["Profit"].sum()
total_orders = filtered_df["Order ID"].nunique()
total_quantity = filtered_df["Quantity"].sum()

c1, c2, c3, c4 = st.columns(4)

c1.metric("Total Sales", f"${total_sales:,.2f}")
c2.metric("Total Profit", f"${total_profit:,.2f}")
c3.metric("Total Orders", f"{total_orders:,}")
c4.metric("Quantity Sold", f"{total_quantity:,}")

st.divider()

# ---------------- CATEGORY SALES ----------------

st.subheader("Sales & Profit Analysis")

col1, col2 = st.columns(2)

category_sales = (
    filtered_df.groupby("Category", as_index=False)["Sales"]
    .sum()
)

fig1 = px.bar(
    category_sales,
    x="Category",
    y="Sales",
    color="Category",
    title="Sales by Category",
    text_auto=".2s"
)

fig1.update_layout(
    template="plotly_white",
    showlegend=False
)

col1.plotly_chart(fig1, use_container_width=True)

# ---------------- REGION PROFIT ----------------

region_profit = (
    filtered_df.groupby("Region", as_index=False)["Profit"]
    .sum()
)

fig2 = px.bar(
    region_profit,
    x="Region",
    y="Profit",
    color="Region",
    title="Profit by Region",
    text_auto=".2s"
)

fig2.update_layout(template="plotly_white")

col2.plotly_chart(fig2, use_container_width=True)

# ---------------- MONTHLY SALES ----------------

st.subheader("Monthly Sales Trend")

monthly_sales = (
    filtered_df.set_index("Order Date")
    .resample("ME")["Sales"]
    .sum()
    .reset_index()
)

fig3 = px.line(
    monthly_sales,
    x="Order Date",
    y="Sales",
    markers=True,
    title="Monthly Sales Performance"
)

fig3.update_layout(template="plotly_white")

st.plotly_chart(fig3, use_container_width=True)

# ---------------- TOP PRODUCTS ----------------

st.subheader("Top 10 Products")

top_products = (
    filtered_df.groupby("Product Name", as_index=False)["Sales"]
    .sum()
    .nlargest(10, "Sales")
    .sort_values("Sales")
)

fig4 = px.bar(
    top_products,
    x="Sales",
    y="Product Name",
    orientation="h",
    title="Top 10 Products by Sales",
    color="Sales"
)

fig4.update_layout(template="plotly_white")

st.plotly_chart(fig4, use_container_width=True)

# ---------------- DATA TABLE ----------------

st.subheader("Sales Data")
# 1. Monthly Sales Heatmap

st.subheader("Monthly Sales Heatmap")

# Month column create
df["Month"] = df["Order Date"].dt.month_name()

# Month order
month_order = [
    "January", "February", "March", "April",
    "May", "June", "July", "August",
    "September", "October", "November", "December"
]

# Sales data group
heatmap_data = df.pivot_table(
    index="Month",
    columns="Category",
    values="Sales",
    aggfunc="sum"
)

# Arrange months
heatmap_data = heatmap_data.reindex(month_order)

# Create heatmap
import plotly.express as px

fig = px.imshow(
    heatmap_data,
    labels=dict(
        x="Category",
        y="Month",
        color="Total Sales"
    ),
    color_continuous_scale="YlGnBu",
    text_auto=".0f",
    aspect="auto"
)

st.plotly_chart(fig, width="stretch")
# 2. Discount vs Profit Analysis

st.subheader("Discount vs Profit Analysis")

fig = px.scatter(
    df,
    x="Discount",
    y="Profit",
    color="Category",
    size="Sales",
    hover_data=["Product Name", "Sub-Category"],
    title="Impact of Discount on Profit",
    labels={
        "Discount": "Discount",
        "Profit": "Profit ($)"
    }
)

fig.add_hline(
    y=0,
    line_dash="dash",
    line_color="red"
)

st.plotly_chart(fig, width="stretch")# 3. Top 10 States by Sales

st.subheader("Top 10 States by Sales")

state_sales = (
    df.groupby("State")["Sales"]
    .sum()
    .sort_values(ascending=False)
    .head(10)
    .reset_index()
)

fig = px.bar(
    state_sales,
    x="Sales",
    y="State",
    orientation="h",
    color="Sales",
    text_auto=".2s",
    title="Top 10 States with Highest Sales",
    color_continuous_scale="Blues"
)

fig.update_layout(
    yaxis={"categoryorder": "total ascending"},
    xaxis_title="Total Sales ($)",
    yaxis_title="State"
)

st.plotly_chart(fig, width="stretch")
# 4. Category and Sub-Category Treemap

st.subheader("Category & Sub-Category Sales Treemap")

treemap_data = (
    df.groupby(["Category", "Sub-Category"])["Sales"]
    .sum()
    .reset_index()
)

fig = px.treemap(
    treemap_data,
    path=["Category", "Sub-Category"],
    values="Sales",
    color="Sales",
    color_continuous_scale="Blues",
    title="Sales Distribution by Category and Sub-Category"
)

st.plotly_chart(fig, width="stretch")
# 5. Monthly Profit Trend

st.subheader("Monthly Profit Trend")

# Extract month from order date
df["Month-Year"] = df["Order Date"].dt.to_period("M").astype(str)

# Calculate monthly profit
monthly_profit = (
    df.groupby("Month-Year")["Profit"]
    .sum()
    .reset_index()
)

# Create line chart
fig = px.line(
    monthly_profit,
    x="Month-Year",
    y="Profit",
    markers=True,
    title="Monthly Profit Trend",
    color_discrete_sequence=["#0072B2"]
)

# Improve graph design
fig.update_traces(
    line=dict(width=3),
    marker=dict(size=8, color="#E69F00")
)

fig.add_hline(
    y=0,
    line_dash="dash",
    line_color="#D55E00",
    annotation_text="Break-even"
)

fig.update_layout(
    xaxis_title="Month",
    yaxis_title="Total Profit ($)",
    plot_bgcolor="#FFFFFF",
    paper_bgcolor="#FFFFFF",
    font=dict(color="#222222", size=13),
    xaxis=dict(showgrid=False),
    yaxis=dict(
        showgrid=True,
        gridcolor="#D9D9D9",
        zeroline=True,
        zerolinecolor="#555555"
    )
)

st.plotly_chart(fig, width="stretch")
# 6. Ship Mode Analysis

st.subheader("Ship Mode Analysis")

ship_data = (
    df.groupby("Ship Mode")
    .agg(
        Total_Orders=("Order ID", "nunique"),
        Total_Sales=("Sales", "sum")
    )
    .reset_index()
)

fig = px.bar(
    ship_data,
    x="Ship Mode",
    y="Total_Orders",
    color="Ship Mode",
    text="Total_Orders",
    title="Orders by Shipping Mode",
    color_discrete_sequence=[
        "#0072B2",
        "#E69F00",
        "#009E73",
        "#CC79A7"
    ]
)

fig.update_traces(
    textposition="outside",
    marker_line_color="#222222",
    marker_line_width=1
)

fig.update_layout(
    plot_bgcolor="white",
    paper_bgcolor="white",
    font=dict(color="#222222", size=13),
    xaxis_title="Shipping Mode",
    yaxis_title="Number of Orders",
    showlegend=False
)

st.plotly_chart(fig, width="stretch")
# 7. Profit by Sub-Category

st.subheader("Profit Analysis by Sub-Category")

subcategory_profit = (
    df.groupby("Sub-Category")["Profit"]
    .sum()
    .sort_values()
    .reset_index()
)

# Positive profit = Blue, Negative profit = Orange
subcategory_profit["Profit Type"] = subcategory_profit["Profit"].apply(
    lambda x: "Profit" if x >= 0 else "Loss"
)

fig = px.bar(
    subcategory_profit,
    x="Profit",
    y="Sub-Category",
    orientation="h",
    color="Profit Type",
    text_auto=".2s",
    title="Profit and Loss by Sub-Category",
    color_discrete_map={
        "Profit": "#0072B2",
        "Loss": "#D55E00"
    }
)

fig.add_vline(
    x=0,
    line_dash="dash",
    line_color="#222222"
)

fig.update_layout(
    plot_bgcolor="white",
    paper_bgcolor="white",
    font=dict(color="#222222", size=13),
    xaxis_title="Total Profit ($)",
    yaxis_title="Sub-Category",
    legend_title="Result"
)

st.plotly_chart(fig, width="stretch")
# 8. Sales vs Quantity Bubble Chart

st.subheader("Sales vs Quantity Analysis")

bubble_data = (
    df.groupby("Category")
    .agg(
        Total_Sales=("Sales", "sum"),
        Total_Quantity=("Quantity", "sum"),
        Total_Profit=("Profit", "sum")
    )
    .reset_index()
)

fig = px.scatter(
    bubble_data,
    x="Total_Quantity",
    y="Total_Sales",
    size="Total_Profit",
    color="Category",
    hover_data=["Total_Profit"],
    text="Category",
    title="Sales vs Quantity by Category",
    color_discrete_map={
        "Furniture": "#0072B2",
        "Office Supplies": "#E69F00",
        "Technology": "#009E73"
    }
)

fig.update_traces(
    marker=dict(
        opacity=0.85,
        line=dict(color="#222222", width=1)
    ),
    textposition="top center"
)

fig.update_layout(
    plot_bgcolor="white",
    paper_bgcolor="white",
    font=dict(color="#222222", size=13),
    xaxis_title="Total Quantity Sold",
    yaxis_title="Total Sales ($)"
)

st.plotly_chart(fig, width="stretch")
# 9. Customer Segment Analysis

st.subheader("Customer Segment Sales & Profit Analysis")

segment_data = (
    df.groupby("Segment")
    .agg(
        Total_Sales=("Sales", "sum"),
        Total_Profit=("Profit", "sum")
    )
    .reset_index()
)

fig = px.bar(
    segment_data,
    x="Segment",
    y=["Total_Sales", "Total_Profit"],
    barmode="group",
    title="Sales vs Profit by Customer Segment",
    color_discrete_map={
        "Total_Sales": "#0072B2",
        "Total_Profit": "#E69F00"
    },
    labels={
        "value": "Amount ($)",
        "variable": "Metric"
    }
)

fig.update_layout(
    plot_bgcolor="white",
    paper_bgcolor="white",
    font=dict(color="#222222", size=13),
    xaxis_title="Customer Segment",
    yaxis_title="Amount ($)",
    legend_title="Analysis"
)

st.plotly_chart(fig, width="stretch")
# 10. Cumulative Sales Area Chart

st.subheader("Cumulative Sales Growth")

# Group sales by month
cumulative_data = (
    df.groupby(df["Order Date"].dt.to_period("M"))["Sales"]
    .sum()
    .reset_index()
)

cumulative_data["Order Date"] = (
    cumulative_data["Order Date"].dt.to_timestamp()
)

# Calculate cumulative sales
cumulative_data["Cumulative Sales"] = (
    cumulative_data["Sales"].cumsum()
)

# Create area chart
fig = px.area(
    cumulative_data,
    x="Order Date",
    y="Cumulative Sales",
    title="Cumulative Sales Growth Over Time",
    color_discrete_sequence=["#0072B2"]
)

fig.update_traces(
    line=dict(width=3, color="#0072B2"),
    fillcolor="rgba(0, 114, 178, 0.25)"
)

fig.update_layout(
    plot_bgcolor="white",
    paper_bgcolor="white",
    font=dict(color="#222222", size=13),
    xaxis_title="Order Date",
    yaxis_title="Cumulative Sales ($)",
    xaxis=dict(showgrid=False),
    yaxis=dict(showgrid=True, gridcolor="#D9D9D9")
)

st.plotly_chart(fig, width="stretch")
# 11. Business Insights Section

st.header("Business Insights & Key Findings")

# Category Analysis
category_sales = df.groupby("Category")["Sales"].sum()
best_category = category_sales.idxmax()

category_profit = df.groupby("Category")["Profit"].sum()
best_profit_category = category_profit.idxmax()

# State Analysis
state_sales = df.groupby("State")["Sales"].sum()
best_state = state_sales.idxmax()

# Sub-Category Loss Analysis
subcategory_profit = df.groupby("Sub-Category")["Profit"].sum()
worst_subcategory = subcategory_profit.idxmin()

# Ship Mode Analysis
ship_orders = df.groupby("Ship Mode")["Order ID"].nunique()
popular_ship_mode = ship_orders.idxmax()

# Display Insights
col1, col2 = st.columns(2)

with col1:
    st.success(f"Highest Sales Category: {best_category}")
    st.info(f"Most Profitable Category: {best_profit_category}")
    st.warning(f"Highest Sales State: {best_state}")

with col2:
    st.error(f"Highest Loss Sub-Category: {worst_subcategory}")
    st.info(f"Most Used Ship Mode: {popular_ship_mode}")
    # 12. Top 10 Customers Analysis

st.header("Top 10 Customers Analysis")

# Calculate customer sales and profit
customer_data = (
    df.groupby("Customer Name")
    .agg(
        Total_Sales=("Sales", "sum"),
        Total_Profit=("Profit", "sum")
    )
    .reset_index()
)

# Select top 10 customers by sales
top_customers = (
    customer_data
    .sort_values("Total_Sales", ascending=False)
    .head(10)
)

# Create chart
fig = px.bar(
    top_customers,
    x="Customer Name",
    y=["Total_Sales", "Total_Profit"],
    barmode="group",
    title="Top 10 Customers by Sales and Profit",
    color_discrete_map={
        "Total_Sales": "#0072B2",
        "Total_Profit": "#E69F00"
    },
    labels={
        "value": "Amount ($)",
        "variable": "Metric"
    }
)

fig.update_layout(
    plot_bgcolor="white",
    paper_bgcolor="white",
    font=dict(color="#222222", size=12),
    xaxis_title="Customer Name",
    yaxis_title="Amount ($)",
    xaxis_tickangle=-45,
    legend_title="Analysis"
)

st.plotly_chart(fig, width="stretch")
# 13. Region-wise Sales and Profit Analysis

st.header("Region-wise Sales & Profit Analysis")

# Calculate region-wise data
region_data = (
    df.groupby("Region")
    .agg(
        Total_Sales=("Sales", "sum"),
        Total_Profit=("Profit", "sum")
    )
    .reset_index()
)

# Create grouped bar chart
fig = px.bar(
    region_data,
    x="Region",
    y=["Total_Sales", "Total_Profit"],
    barmode="group",
    title="Sales and Profit by Region",
    color_discrete_map={
        "Total_Sales": "#0072B2",
        "Total_Profit": "#E69F00"
    },
    labels={
        "value": "Amount ($)",
        "variable": "Metric"
    }
)

fig.update_layout(
    plot_bgcolor="white",
    paper_bgcolor="white",
    font=dict(color="#222222", size=13),
    xaxis_title="Region",
    yaxis_title="Amount ($)",
    legend_title="Business Metrics"
)

st.plotly_chart(fig, width="stretch")


st.dataframe(
    filtered_df,
    use_container_width=True,
    hide_index=True
)

st.caption("Superstore Sales Analysis | Built with Python, Pandas, Streamlit and Plotly")