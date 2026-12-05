# AI Data Analyzer 🤖📊

An AI-powered data analysis application that allows users to upload datasets, ask questions in natural language, generate SQL queries, visualize results, and receive AI-driven insights.

Built using **Python, Streamlit, Google Gemini, DuckDB, Pandas, Plotly, and LangGraph**.

## 🚀 Project Overview

AI Data Analyzer simplifies data analysis by allowing users to interact with their datasets using natural language instead of manually writing SQL queries or performing complex operations.

The application uses Google's Gemini API to understand user questions and generate SQL queries. DuckDB executes the generated queries, Plotly creates visualizations, and LangGraph orchestrates the AI agent workflow, including SQL error correction.

## ✨ Key Features

- **Dataset Upload:** Upload CSV and Excel files for analysis.
- **Automated Data Profiling:** Explore dataset dimensions, missing values, duplicate records, data types, and descriptive statistics.
- **Data Cleaning:** Handle missing values and remove duplicate records.
- **Natural Language to SQL:** Convert user questions into SQL queries using Google Gemini.
- **SQL Query Execution:** Execute generated SQL queries using DuckDB.
- **AI-Powered Insights:** Generate meaningful findings and analytical summaries from query results.
- **Automatic Visualization:** Create interactive visualizations using Plotly.
- **Agentic Workflow:** Use LangGraph to coordinate SQL generation, execution, error detection, and query correction.

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Streamlit | Interactive web application |
| Google Gemini API | Natural language understanding and AI insights |
| Pandas | Data manipulation and analysis |
| DuckDB | SQL query execution |
| Plotly | Interactive data visualization |
| LangGraph | AI agent workflow orchestration |
| Python-dotenv | Environment variable management |

## 🏗️ Project Architecture

```text
AI-Data-Analyzer/
│
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── data/
│
└── tools/
    ├── data_cleaning.py
    ├── ai_engine.py
    ├── sql_engine.py
    ├── visualization.py
    └── agent.py
```

### Workflow

1. User uploads a CSV or Excel dataset.
2. Pandas processes and profiles the uploaded data.
3. User enters a question in natural language.
4. Gemini generates an SQL query based on the dataset schema.
5. LangGraph manages the agent workflow.
6. DuckDB executes the generated SQL query.
7. If execution fails, the agent attempts to repair the SQL query.
8. Plotly generates visualizations from the query results.
9. Gemini provides analytical insights.

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/adwaitha-t/AI-Data-Analyst.git
```

### 2. Navigate to the project directory

```bash
cd AI-Data-Analyst
```

### 3. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure the Gemini API key

Create a `.env` file in the project root directory:

```env
GEMINI_API_KEY=your_gemini_api_key
```

Get your API key from [Google AI Studio](https://aistudio.google.com/).

**Important:** Never upload your `.env` file or expose your API key publicly.

### 6. Run the application

```bash
streamlit run app.py
```

The application will open in your browser.

## 💡 Example Questions

After uploading a dataset, try asking:

- Show the top 5 products by sales.
- Calculate total sales by category.
- Find the average quantity sold.
- Identify the highest revenue-generating product.
- Show the distribution of sales across categories.

## 🔮 Future Improvements

- Conversation memory for contextual follow-up questions.
- Support for additional database connections.
- Advanced visualization recommendations.
- Export analytical reports.
- More sophisticated multi-agent analysis workflows.

## 👩‍💻 Author

**Adwaitha T**

Ceramic Engineering Undergraduate | NIT Rourkela

GitHub: [@adwaitha-t](https://github.com/adwaitha-t)

---

⭐ If you find this project interesting, consider giving the repository a star!
