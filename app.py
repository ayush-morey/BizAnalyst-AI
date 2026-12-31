
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path


px.defaults.color_discrete_sequence = [
    "#38BDF8",
    "#818CF8",
    "#2DD4BF",
    "#2563EB",
    "#A78BFA"
]

# PAGE CONFIGURATION
st.set_page_config(
    page_title="BizAnalyst AI",
    page_icon="📊",
    layout="wide"
)


st.markdown("""
<style>

[data-testid="stMetric"] {
    background-color: #1E293B;
    border: 1px solid #334155;
    border-radius: 15px;
    padding: 20px;
    box-shadow: 0 4px 12px rgba(0,0,0,0.2);
}

[data-testid="stMetricValue"] {
    color: #38BDF8;
    font-size: 28px;
    font-weight: 700;
}

[data-testid="stMetricLabel"] {
    color: #CBD5E1;
}

[data-testid="stSidebar"] {
    border-right: 1px solid #334155;
}

.stButton > button {
    border-radius: 10px;
    font-weight: 600;
}

h1, h2, h3 {
    font-weight: 700;
}

</style>
""", unsafe_allow_html=True)


# SIDEBAR
st.sidebar.title("📊 BizAnalyst AI")
st.sidebar.caption("Intelligent Business Analytics")

page = st.sidebar.radio(
    "Navigation",
    [
        "Overview",
        "Data Explorer",
        "Business Insights",
        "AI Analyst",
        "Reports"
    ]
)

st.sidebar.divider()

uploaded_file = st.sidebar.file_uploader(
    "Upload Business Dataset",
    type=["csv", "xlsx"]
)

# LOAD DATASET
try:
    if uploaded_file is not None:
        if uploaded_file.name.endswith(".csv"):
            df = pd.read_csv(uploaded_file, encoding="latin1")
        else:
            df = pd.read_excel(uploaded_file)
    else:
        path = Path(__file__).parent / "cleaned_superstore.csv"
        df = pd.read_csv(path)

except Exception as e:
    st.error(f"Unable to load dataset: {e}")
    st.stop()

df.columns = df.columns.str.strip()

required = [
    "Sales", "Profit", "Quantity", "Discount",
    "Region", "Category", "Sub-Category", "Segment"
]

missing = [col for col in required if col not in df.columns]

if missing:
    st.error(f"Missing required columns: {missing}")
    st.stop()

for col in ["Sales", "Profit", "Quantity", "Discount"]:
    df[col] = pd.to_numeric(df[col], errors="coerce")

if df[required].isna().any().any():
    st.error("Dataset contains missing or invalid values.")
    st.stop()

st.sidebar.success(f"{len(df):,} records loaded")

# FILTERS
st.sidebar.subheader("Business Filters")

regions = st.sidebar.multiselect(
    "Select Region",
    sorted(df["Region"].unique()),
    default=sorted(df["Region"].unique())
)

categories = st.sidebar.multiselect(
    "Select Category",
    sorted(df["Category"].unique()),
    default=sorted(df["Category"].unique())
)

filtered_df = df[
    df["Region"].isin(regions) &
    df["Category"].isin(categories)
]

if filtered_df.empty:
    st.warning("Please select at least one region and category.")
    st.stop()

# KPI CALCULATIONS
sales = filtered_df["Sales"].sum()
profit = filtered_df["Profit"].sum()
quantity = filtered_df["Quantity"].sum()
margin = (profit / sales * 100) if sales else 0
discount = filtered_df["Discount"].mean() * 100

# HEADER
st.title("📊 BizAnalyst AI")
st.caption("Transforming Business Data into Intelligent Decisions")

st.divider()

# OVERVIEW PAGE
if page == "Overview":

    st.header("Business Performance Overview")

    c1, c2, c3, c4, c5 = st.columns(5)

    c1.metric("Total Sales", f"${sales:,.0f}")
    c2.metric("Total Profit", f"${profit:,.0f}")
    c3.metric("Units Sold", f"{quantity:,.0f}")
    c4.metric("Profit Margin", f"{margin:.2f}%")
    c5.metric("Avg. Discount", f"{discount:.2f}%")

    st.divider()

    left, right = st.columns(2)

    category_sales = filtered_df.groupby(
        "Category", as_index=False
    )["Sales"].sum()

    region_profit = filtered_df.groupby(
        "Region", as_index=False
    )["Profit"].sum()

    with left:
        fig = px.bar(
            category_sales,
            x="Category",
            y="Sales",
            color="Category",
            title="Sales by Category",
            text_auto=".2s"
        )
        st.plotly_chart(fig)

    with right:
        fig = px.bar(
            region_profit,
            x="Region",
            y="Profit",
            color="Region",
            title="Profit by Region",
            text_auto=".2s"
        )
        st.plotly_chart(fig)

    segment_sales = filtered_df.groupby(
        "Segment", as_index=False
    )["Sales"].sum()

    fig = px.pie(
        segment_sales,
        names="Segment",
        values="Sales",
        hole=0.5,
        title="Sales by Customer Segment"
    )

    st.plotly_chart(fig)

# DATA EXPLORER PAGE
elif page == "Data Explorer":

    st.header("Data Explorer")

    c1, c2, c3 = st.columns(3)

    c1.metric("Records", len(filtered_df))
    c2.metric("Columns", len(filtered_df.columns))
    c3.metric("Missing Values", int(filtered_df.isna().sum().sum()))

    st.subheader("Dataset Preview")
    st.dataframe(filtered_df)

    st.subheader("Statistical Summary")
    st.dataframe(filtered_df.describe())

    st.subheader("Data Quality")

    st.write(
        "Identical records:",
        int(filtered_df.duplicated().sum())
    )

    st.info(
        "Identical records are retained because "
        "unique transaction IDs are unavailable."
    )

# BUSINESS INSIGHTS PAGE
elif page == "Business Insights":

    st.header("Business Insights")

    category = filtered_df.groupby("Category")["Sales"].sum()
    region = filtered_df.groupby("Region")["Profit"].sum()

    st.success(
        f"Highest Sales Category: {category.idxmax()} "
        f"(${category.max():,.2f})"
    )

    st.success(
        f"Highest Profit Region: {region.idxmax()} "
        f"(${region.max():,.2f})"
    )

    subcategory = filtered_df.groupby(
        "Sub-Category", as_index=False
    )["Profit"].sum()

    loss = subcategory[subcategory["Profit"] < 0]

    st.subheader("Loss-Making Subcategories")

    if loss.empty:
        st.success("No loss-making subcategories in this selection.")
    else:
        st.dataframe(loss)

    fig = px.bar(
        subcategory.sort_values("Profit"),
        x="Profit",
        y="Sub-Category",
        orientation="h",
        color="Profit",
        color_continuous_scale="RdYlGn",
        color_continuous_midpoint=0,
        title="Sub-Category Profitability",
        height=600
    )

    st.plotly_chart(fig)

    st.subheader("Discount Analysis")

    discount_data = filtered_df.groupby(
        "Discount", as_index=False
    )[["Sales", "Profit"]].sum()

    fig = px.bar(
        discount_data,
        x="Discount",
        y="Profit",
        color="Profit",
        title="Profit at Different Discount Levels"
    )

    st.plotly_chart(fig)

# AI ANALYST PAGE

elif page == "AI Analyst":

    from ai_agent import ask_ai

    st.header("🤖 AI Business Analyst")

    st.caption(
        "Ask business questions and get intelligent insights."
    )

    api_key = st.sidebar.text_input(
        "Enter Gemini API Key",
        type="password"
    )

    if not api_key:
        st.info("Enter your Gemini API key in the sidebar.")

    else:

        st.success("API key entered. Ready to ask questions.")

        if "messages" not in st.session_state:
            st.session_state.messages = []

        if st.button("Clear Chat"):
            st.session_state.messages = []
            st.rerun()

        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])

        question = st.chat_input(
            "Ask a question about your business data..."
        )

        if question:

            st.session_state.messages.append({
                "role": "user",
                "content": question
            })

            with st.chat_message("user"):
                st.markdown(question)

            with st.chat_message("assistant"):

                with st.spinner("Analyzing business data..."):

                    try:
                        answer = ask_ai(
                            question,
                            filtered_df,
                            api_key
                        )

                        st.markdown(answer)

                        st.session_state.messages.append({
                            "role": "assistant",
                            "content": answer
                        })

                    except Exception as e:
                        st.error(
                            f"AI request failed: {type(e).__name__} | Status: {getattr(e, 'code', 'Unknown')}"
                        )

elif page == "Reports":

    st.header("Business Reports")

    report = f"""
BIZANALYST AI - BUSINESS PERFORMANCE REPORT

Total Records: {len(filtered_df):,}
Total Sales: ${sales:,.2f}
Total Profit: ${profit:,.2f}
Total Quantity Sold: {quantity:,.0f}
Profit Margin: {margin:.2f}%
Average Discount: {discount:.2f}%

Selected Regions: {', '.join(regions)}
Selected Categories: {', '.join(categories)}
"""

    st.text(report)

    st.download_button(
        "Download Business Report",
        data=report,
        file_name="business_report.txt",
        mime="text/plain"
    )

    st.download_button(
        "Download Filtered Dataset",
        data=filtered_df.to_csv(index=False),
        file_name="business_data.csv",
        mime="text/csv"
    )

# FOOTER
st.divider()
st.caption("BizAnalyst AI | Developed by Ayush Morey")
