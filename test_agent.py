
import pandas as pd

from tools.agent import run_agent

df = pd.DataFrame({
    "product": ["Laptop", "Phone", "Tablet", "Laptop", "Phone"],
    "sales": [50000, 30000, 20000, 45000, 35000],
    "quantity": [5, 10, 4, 3, 8]
})

question = "Show the top 2 products by total sales."

print("Starting AI Agent...")

response = run_agent(question, df)

print("\nGenerated SQL:")
print(response["sql_query"])

print("\nAttempts:")
print(response["attempts"])

if response["error"]:
    print("\nAgent Error:")
    print(response["error"])

else:
    print("\nQuery Results:")
    print(response["result"])

    print("\nAI Insights:")
    print(response["insights"])

