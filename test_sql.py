
import pandas as pd

from tools.ai_engine import generate_sql
from tools.sql_engine import execute_sql

# Sample dataset
df = pd.DataFrame({
    "product": ["Laptop", "Phone", "Tablet", "Laptop", "Phone"],
    "sales": [50000, 30000, 20000, 45000, 35000],
    "quantity": [5, 10, 4, 3, 8]
})

question = "Show the top 2 products by total sales."

print("Generating SQL...")

sql_query = generate_sql(question, df)

print("\nGenerated SQL:")
print(sql_query)

print("\nExecuting SQL...")

result = execute_sql(df, sql_query)

print("\nQuery Results:")
print(result)
