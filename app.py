"""BizAnalyst AI 2.0 — universal Streamlit dashboard.

Keep this file beside universal_agent.py and cleaned_superstore.csv (optional).
"""
import hashlib
import io
import re
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="BizAnalyst AI 2.0", page_icon="📊", layout="wide")
st.markdown("""
<style>
[data-testid="stMetric"] {background:#1E293B;border:1px solid #334155;
    border-radius:15px;padding:16px;}
[data-testid="stMetricValue"] {color:#38BDF8;font-weight:700;font-size:25px;}
[data-testid="stSidebar"] {border-right:1px solid #334155;}
.stButton > button {border-radius:10px;}
</style>
""", unsafe_allow_html=True)
px.defaults.color_discrete_sequence = ["#38BDF8", "#818CF8", "#2DD4BF", "#2563EB", "#A78BFA"]


def normalized(name):
    return re.sub(r"[^a-z0-9]", "", str(name).lower())


def business_kpis(data):
    mapping = {normalized(c): c for c in data.columns}

    def numeric(*names):
        for name in names:
            col = mapping.get(name)
            if col is not None and pd.api.types.is_numeric_dtype(data[col]):
                return col
        return None

    sales = numeric("sales", "revenue", "totalsales")
    profit = numeric("profit", "totalprofit", "netprofit")
    qty = numeric("quantity", "orderquantity", "unitssold")
    metrics = {}
    for name, col in [("Total Sales", sales), ("Total Profit", profit),
                      ("Total Quantity", qty)]:
        if col is not None:
            value = data[col].sum(min_count=1)
            metrics[name] = f"{value:,.2f}" if pd.notna(value) else "N/A"
    if sales is not None and profit is not None:
        s, p = data[sales].sum(min_count=1), data[profit].sum(min_count=1)
        if pd.notna(s) and pd.notna(p) and s != 0:
            metrics["Profit Margin"] = f"{100*p/s:.2f}%"
    for label, aliases in [("Unique Orders", ["orderid", "ordid"]),
                           ("Unique Customers", ["customerid", "custid"])]:
        col = next((mapping[n] for n in aliases if n in mapping), None)
        if col is not None:
            metrics[label] = f"{data[col].nunique():,}"
    metrics["Total Records"] = f"{len(data):,}"
    return metrics


def group_chart(data, grouping, measure, method, title):
    # Use unique internal names so arbitrary source headers cannot collide.
    source = pd.DataFrame({"Group": data[grouping].astype("string").fillna("(Missing)")})
    if method == "Count records":
        summary = source.groupby("Group").size().rename("Value").reset_index()
    else:
        source["Value"] = data[measure]
        grouped = source.groupby("Group")["Value"]
        summary = (grouped.sum(min_count=1) if method == "Sum" else grouped.mean()).dropna().reset_index()
    summary = summary.nlargest(15, "Value").sort_values("Value")
    fig = px.bar(summary, x="Value", y="Group", orientation="h", color="Value",
                 title=title, color_continuous_scale="Teal")
    fig.update_layout(xaxis_title="Records" if method == "Count records" else f"{method} of {measure}",
                      yaxis_title=grouping, coloraxis_showscale=False)
    return fig, summary


st.sidebar.title("📊 BizAnalyst AI 2.0")
st.sidebar.caption("Universal AI Data Analyst")
page = st.sidebar.radio("Navigation", ["Overview", "Data Explorer", "Business Insights", "AI Analyst", "Reports"])
st.sidebar.divider()
uploaded = st.sidebar.file_uploader("Upload Business Dataset", type=["csv", "xlsx"])
try:
    sheet = ""
    if uploaded is not None:
        raw = uploaded.getvalue()
        name = uploaded.name
        if name.lower().endswith(".csv"):
            try:
                df = pd.read_csv(io.BytesIO(raw))
            except UnicodeDecodeError:
                df = pd.read_csv(io.BytesIO(raw), encoding="latin1")
        else:
            with pd.ExcelFile(io.BytesIO(raw)) as workbook:
                sheet = st.sidebar.selectbox("Excel Sheet", workbook.sheet_names)
                df = pd.read_excel(workbook, sheet_name=sheet)
    else:
        path = Path(__file__).parent / "cleaned_superstore.csv"
        if not path.exists():
            st.title("BizAnalyst AI 2.0")
            st.info("Upload a CSV or XLSX file using the sidebar to get started.")
            st.stop()
        name = path.name
        raw = path.read_bytes()
        df = pd.read_csv(io.BytesIO(raw))
except Exception as e:
    st.error(f"Unable to read dataset: {type(e).__name__}. Check the file format.")
    st.stop()

if df.empty:
    st.warning("The dataset contains no records.")
    st.stop()
df.columns = df.columns.map(str)
if df.columns.duplicated().any() or df.columns.str.lower().duplicated().any():
    st.error("Rename duplicate column headers before uploading.")
    st.stop()

dataset_id = hashlib.sha256(raw).hexdigest() + sheet
numeric = list(df.select_dtypes(include="number").columns)
# Avoid treating numeric identifier columns as business measures by default.
measures = [c for c in numeric if not (normalized(c) == "id" or
    re.search(r"(?:^|[ _])id$", c, re.I) or c.endswith("ID"))]
categories = list(df.select_dtypes(include=["object", "string", "category", "bool"]).columns)
# Low-cardinality numerical columns may be suitable groups as well.
groups = [c for c in df.columns if 1 < df[c].nunique() <= 100 and (c in categories or c not in measures)]
if not groups:
    groups = [c for c in categories if df[c].nunique() > 0]
st.sidebar.success(f"{len(df):,} records loaded")
st.sidebar.subheader("Dynamic Filters")
filtered = df
signature = ""
filter_cols = [c for c in groups if df[c].nunique() <= 100]
if filter_cols:
    selected_col = st.sidebar.selectbox("Filter column", [None]+filter_cols,
                                       format_func=lambda v: "All records" if v is None else v,
                                       key="filter_"+dataset_id)
    if selected_col is not None:
        labels = df[selected_col].astype("string").fillna("(Missing)")
        options = sorted(labels.unique().tolist())
        values = st.sidebar.multiselect("Select values", options, default=options,
                                      key="values_"+dataset_id+selected_col)
        filtered = df[labels.isin(values)].copy()
        signature = repr((selected_col, values))

if filtered.empty:
    st.warning("No rows match your filters. Select more values.")
    st.stop()

kpis = business_kpis(filtered)
st.title("📊 BizAnalyst AI 2.0")
st.caption(f"Universal Business Analytics | {name} | {len(filtered):,} selected records")
st.divider()

if page == "Overview":
    st.header("Business Performance Overview")
    columns = st.columns(3)
    for i, (label, value) in enumerate(kpis.items()):
        columns[i % 3].metric(label, value)
    a, b, c = st.columns(3)
    a.metric("Columns", len(filtered.columns))
    b.metric("Missing Values", int(filtered.isna().sum().sum()))
    c.metric("Identical Records", int(filtered.duplicated().sum()))
    st.subheader("Dynamic Business Charts")
    left, right = st.columns(2)
    with left:
        if measures:
            default = next((i for i, col in enumerate(measures) if normalized(col) in ("sales", "revenue")), 0)
            measure = st.selectbox("Numerical column", measures, index=default)
            st.plotly_chart(px.histogram(filtered, x=measure, title=f"Distribution of {measure}"))
        else:
            measure = None
            st.info("No numerical business measures detected.")
    with right:
        if groups:
            group = st.selectbox("Group by", groups)
            methods = ["Count records"] if measure is None else ["Sum", "Average", "Count records"]
            choice = st.selectbox("Aggregation", methods)
            fig, _ = group_chart(filtered, group, measure, choice, "Group comparison")
            st.plotly_chart(fig)
        elif measure is not None:
            st.plotly_chart(px.box(filtered, y=measure, title=f"Spread of {measure}"))
        else:
            st.info("Explore the dataset on the Data Explorer page.")

elif page == "Data Explorer":
    st.header("Data Explorer")
    st.dataframe(filtered)
    st.subheader("Column Information")
    st.dataframe(pd.DataFrame({"Column": filtered.columns,
        "Data Type": filtered.dtypes.astype(str).values,
        "Missing Values": filtered.isna().sum().values,
        "Unique Values": filtered.nunique().values}))
    st.subheader("Statistical Summary")
    if measures:
        st.dataframe(filtered[measures].describe())
    st.caption("Identical records are retained. Review them before deleting.")

elif page == "Business Insights":
    st.header("Business Insights")
    if groups:
        group = st.selectbox("Group by", groups)
        measure = st.selectbox("Measure", measures) if measures else None
        method = st.selectbox("Aggregation", ["Sum", "Average", "Count records"] if measure else ["Count records"])
        fig, summary = group_chart(filtered, group, measure, method, "Group performance")
        if not summary.empty:
            highest = summary.loc[summary["Value"].idxmax()]
            st.success(f"Highest group: {highest['Group']} — {highest['Value']:,.2f}")
        st.plotly_chart(fig)
    if len(measures) >= 2:
        st.subheader("Correlation Analysis")
        selected_measures = st.multiselect("Columns to compare", measures, default=measures[:12])
        if len(selected_measures) >= 2:
            st.plotly_chart(px.imshow(filtered[selected_measures].corr(), text_auto=".2f",
                                       color_continuous_scale="RdBu_r", zmin=-1, zmax=1))
        st.caption("Correlation does not establish causation.")
    if not groups and len(measures) < 2:
        st.info("Use Data Explorer to inspect available columns.")

elif page == "AI Analyst":
    st.header("🤖 Universal AI Business Analyst")

    import hmac
    import threading
    import time

    try:
        server_key = str(st.secrets.get("GEMINI_API_KEY", ""))
        private_code = str(st.secrets.get("DEMO_ACCESS_CODE", ""))
    except Exception:
        server_key = ""
        private_code = ""

    @st.cache_resource
    def demo_usage():
        return {"lock": threading.Lock(), "requests": []}

    def reserve_demo_request():
        usage = demo_usage()
        now = time.monotonic()

        with usage["lock"]:

            usage["requests"] = [
                t for t in usage["requests"]
                if now - t < 86400
            ]

            if len(usage["requests"]) >= 30:
                return False

            if sum(now - t < 60 for t in usage["requests"]) >= 3:
                return False

            usage["requests"].append(now)

            return True

    modes = ["Use my own Gemini API key"]

    if server_key and private_code:
        modes.insert(0, "Use demo access")

    mode = st.sidebar.radio("AI Access Method", modes)

    using_demo = mode == "Use demo access"

    api_key = ""

    if using_demo:

        entered_code = st.sidebar.text_input(
            "Enter Demo Access Code",
            type="password"
        )

        if entered_code and hmac.compare_digest(
            entered_code.encode(),
            private_code.encode()
        ):
            api_key = server_key
            st.sidebar.success("Demo access authorized!")

        elif entered_code:
            st.sidebar.warning("Incorrect demo access code.")

        used = st.session_state.get("demo_uses", 0)

        st.sidebar.caption(
            f"Demo questions remaining: {max(0, 5-used)}"
        )

    else:

        api_key = st.sidebar.text_input(
            "Enter Gemini API Key",
            type="password"
        )

    consent = st.checkbox("Allow dataset column names and SQL query results to be sent to Gemini AI.",
                         key="consent_"+dataset_id)
    context = dataset_id + signature
    if st.session_state.get("dataset_context") != context:
        st.session_state.dataset_context = context
        st.session_state.messages_v2 = []
    if st.button("Clear Chat"):
        st.session_state.messages_v2 = []
        st.rerun()
    for message in st.session_state.messages_v2:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
    if api_key and consent:
        question = st.chat_input("Ask about your selected dataset...")

        if question:

            if using_demo:

                used = st.session_state.get("demo_uses", 0)

                if used >= 5:
                    st.warning("Session demo limit reached.")
                    st.stop()

                if not reserve_demo_request():
                    st.warning("Shared demo limit reached. Try again later.")
                    st.stop()

                st.session_state.demo_uses = used + 1

            st.session_state.messages_v2.append({"role": "user", "content": question})
            with st.chat_message("user"):
                st.markdown(question)
            with st.chat_message("assistant"), st.spinner("Analyzing data..."):
                try:
                    from universal_agent import ask_universal_ai
                    answer = ask_universal_ai(question, filtered, api_key)
                    st.markdown(answer)
                    st.session_state.messages_v2.append({"role": "assistant", "content": answer})
                except Exception as e:
                    st.error(f"AI request failed: {type(e).__name__} | Status: {getattr(e, 'code', 'Unknown')}")
    else:
        st.info("Choose an AI access method, enter your credentials and confirm data sharing.")
    st.caption("Questions are processed independently; the visible chat history is not sent to the model.")

elif page == "Reports":
    st.header("Business Reports")
    report = f"BizAnalyst AI 2.0\nDataset: {name}\nRows: {len(filtered):,}\nColumns: {len(filtered.columns)}\n"
    report += f"Missing Values: {filtered.isna().sum().sum()}\nIdentical Records: {filtered.duplicated().sum()}\n"
    report += "\nBUSINESS KPIs\n" + "\n".join(f"{n}: {v}" for n,v in kpis.items())
    if measures:
        report += "\n\nSTATISTICAL SUMMARY\n" + filtered[measures].describe().to_string()
    st.text(report)
    st.download_button("Download Business Report", report, "business_report.txt", "text/plain")
    st.download_button("Download Filtered Dataset", filtered.to_csv(index=False), "filtered_dataset.csv", "text/csv")

st.divider()
st.caption("BizAnalyst AI 2.0 | Developed by Ayush Morey")
