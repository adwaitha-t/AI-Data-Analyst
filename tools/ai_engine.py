
import os
from pathlib import Path
from dotenv import load_dotenv
from google import genai

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env", override=True)

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY not found. Check your root .env file.")

client = genai.Client(api_key=api_key)


def ask_openai(question, dataset_info):

    prompt = f"""
    You are an expert data analyst.

    Dataset information:
    {dataset_info}

    User question:
    {question}

    Answer clearly based on the dataset.
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    return response.text


def generate_sql(question, df):

    schema = "\n".join(
        [f"{column}: {dtype}" for column, dtype in df.dtypes.items()]
    )

    prompt = f"""
    You are an expert SQL developer specializing in DuckDB.

    The uploaded dataset is available as a table named uploaded_data.

    Dataset schema:
    {schema}

    User question:
    {question}

    Instructions:
    1. Generate a valid DuckDB SQL query.
    2. Use only the columns provided in the schema.
    3. Generate only SELECT queries.
    4. Do not generate INSERT, UPDATE, DELETE or DROP statements.
    5. Do not invent column names.
    6. Return only the SQL query without Markdown formatting.
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    sql_query = response.text.strip()

    # Remove Markdown code fences if returned
    sql_query = sql_query.replace("```sql", "")
    sql_query = sql_query.replace("```", "")

    return sql_query.strip()

def generate_insights(question, result):

    if result.empty:
        return "No results available to analyze."

    result_data = result.head(50).to_string(index=False)

    prompt = f"""
    You are an experienced data analyst.

    The user asked:
    {question}

    Here are the query results:

    {result_data}

    Analyze these results and provide:

    1. Key findings
    2. Important trends or patterns
    3. Highest and lowest performing categories,
       if applicable
    4. Three useful business insights

    Only make claims supported by the provided results.
    Do not invent numbers or trends.

    Present your response using clear headings
    and concise bullet points.
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    return response.text


def repair_sql(question, df, failed_sql, error_message):

    schema = "\n".join(
        [f"{column}: {dtype}" for column, dtype in df.dtypes.items()]
    )

    prompt = f"""
    You are an expert DuckDB SQL developer.

    Dataset table: uploaded_data

    Dataset schema:
    {schema}

    Original user question:
    {question}

    Failed SQL query:
    {failed_sql}

    DuckDB error:
    {error_message}

    Correct the SQL query.

    Rules:
    1. Generate only one SELECT statement.
    2. Use only the provided columns.
    3. Use DuckDB SQL syntax.
    4. Do not use INSERT, UPDATE, DELETE or DROP.
    5. Return only the corrected SQL query.
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    sql = response.text.strip()
    sql = sql.replace("```sql", "").replace("```", "")

    return sql.strip()
