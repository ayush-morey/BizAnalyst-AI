# 📊 BizAnalyst AI 2.0

### Universal AI-Powered Business Data Analyst Agent

Developed by Ayush Morey

[Live Application](https://bizanalyst-ai-ayush.streamlit.app)

## 🚀 Project Overview

BizAnalyst AI 2.0 is an intelligent business analytics
application that transforms uploaded datasets into
interactive dashboards, statistical analysis and
AI-powered business insights.

Unlike traditional dashboards with predefined columns,
BizAnalyst AI adapts to different tabular datasets
without requiring changes to the Python code.

## ✨ Key Features

- Universal CSV and Excel dataset upload
- Automatic column and data type detection
- Dynamic business KPI calculations
- Interactive data visualizations
- Dataset quality and statistical analysis
- Missing value and duplicate record detection
- Dynamic business filters
- Natural Language to SQL analysis
- Gemini-powered AI chatbot
- Secure demo access with usage limits
- Downloadable analytical reports

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application development |
| Pandas | Data processing and analysis |
| NumPy | Numerical computing |
| SQLite | SQL query execution |
| Streamlit | Interactive web application |
| Plotly | Data visualization |
| Gemini API | Generative AI and tool calling |
| GitHub | Source code management |
| Streamlit Cloud | Application deployment |

## 🧠 System Architecture

```mermaid
flowchart TD
    A[User Uploads Dataset] --> B[Pandas Data Processing]
    B --> C[Automatic Column Detection]
    C --> D[Dynamic KPI Dashboard]
    C --> E[SQLite Database]
    F[User Business Question] --> G[Gemini AI Agent]
    G --> H[Read-Only SQL Query]
    H --> E
    E --> I[Calculated Results]
    I --> G
    G --> J[Business Insights]
    D --> K[Interactive Reports]
```

## 📱 Application Modules

### 1. Overview Dashboard

Automatically calculates available business KPIs
and displays interactive charts.

### 2. Data Explorer

Displays dataset records, column information,
missing values and descriptive statistics.

### 3. Business Insights

Provides grouped comparisons, statistical
analysis and correlation visualizations.

### 4. AI Analyst

Allows users to ask questions in natural language.
The AI agent uses analytical tools and read-only SQL
queries to obtain results from the selected dataset.

### 5. Reports

Allows users to download analytical reports
and filtered datasets.

## 📈 Tested Datasets

| Dataset | Records | Columns |
|---|---:|---:|
| Sample Superstore | 9,993 | 13 |
| Market Fact | 8,399 | 10 |
| Orders Dimension | 5,506 | 4 |
| Shipping Dimension | 7,701 | 4 |

## 💡 Sample Business Findings

Based on the Market Fact dataset:

- Total Sales: 14,915,600.82
- Total Profit: 1,521,767.98
- Profit Margin: 10.20%
- Unique Orders: 5,506
- Unique Customers: 1,832
- Highest Sales Product: Prod_17
- Highest Profit Product: Prod_4

## ⚙️ Installation

Clone the repository:

```bash
git clone https://github.com/ayush-morey/BizAnalyst-AI.git
cd BizAnalyst-AI
```

Install the required libraries:

```bash
pip install -r requirements.txt
```

Run the application:

```bash
streamlit run app.py
```

## 🔐 Security and AI Access

Users can provide their own Gemini API key or use
authorized demo access.

Shared credentials are managed through Streamlit Secrets
and are not included in the source code.

The demo includes temporary in-memory usage limits.
These limits may reset when the server restarts.

AI analysis requires user consent before dataset
schemas and SQL results are sent to Gemini.

Avoid uploading confidential or sensitive datasets.

## 📌 Current Limitations

- Supports tabular CSV and XLSX datasets.
- Analyzes one uploaded dataset or Excel sheet at a time.
- Automatic KPIs depend on recognized columns.
- AI-generated interpretations should be verified.
- Complex date formats may require preprocessing.
- API availability and usage depend on provider limits.

## 🔮 Future Enhancements

- Multiple dataset integration and SQL joins
- Automated PDF reports
- Sales forecasting
- Anomaly detection
- Advanced data cleaning
- More flexible dashboard customization

## 👨‍💻 Developer

**Ayush Morey**

Data Science and Business Analytics

B.Tech in Mechanical Engineering

Skills: Python | SQL | Power BI | Data Analytics |
Business Analytics | Generative AI

GitHub: https://github.com/ayush-morey

## 🌐 Live Demo

https://bizanalyst-ai-ayush.streamlit.app

---

Built to transform raw business data into
meaningful and actionable insights.

Enter your Gemini API key on the AI Analyst page.

## Developer

Ayush Morey
Data Science and Business Analytics
