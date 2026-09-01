# AI-Data-Analyst
AI Data Analyst Dashboard — Developed an AI-powered Streamlit application that enables natural-language data analysis by converting user queries into SQL using an LLM and executing them with DuckDB. Supports CSV/Excel datasets with automated preprocessing and interactive result visualization.

# AI Data Analyst Dashboard

An AI-powered data analysis application that enables users to analyze CSV and Excel datasets using natural language. The application uses an LLM to convert user questions into SQL queries, executes them with DuckDB, and presents results through an interactive Streamlit dashboard.

## Key Features

* Upload and analyze CSV and Excel datasets
* Automatic data type detection and preprocessing
* Natural language to SQL query generation using an LLM
* Fast SQL execution with DuckDB
* Interactive dataset preview and query results
* No SQL or programming knowledge required

## Workflow

```text
Dataset Upload
      ↓
Data Preprocessing
      ↓
DuckDB Table
      ↓
Natural Language Query
      ↓
LLM → SQL Generation
      ↓
DuckDB Execution
      ↓
Results & Insights
```

## Tech Stack

* **Language:** Python
* **AI:** OpenAI API / LLM
* **Data:** Pandas, DuckDB
* **Frontend:** Streamlit
* **Query Language:** SQL

## Example Queries

```text
What is the average revenue per region?
Which product category has the highest sales?
Show the top 5 customers by revenue.
How many transactions occurred each month?
```

## Installation

```bash
git clone https://github.com/your-username/ai-data-analyst-dashboard.git
cd ai-data-analyst-dashboard
pip install -r requirements.txt
```

Add your OpenAI API key through the Streamlit interface and run:

```bash
streamlit run ai_data_analyst_dashboard.py
```

## Future Improvements

* Automatic chart generation
* Multi-file dataset analysis
* Advanced data visualization
* Larger dataset support
* Vector database integration
* AI agent and tool-calling capabilities

## Author

**Adwaitha T**

AI and Data Analytics Enthusiast
