
import duckdb


def execute_sql(df, sql_query):

    connection = duckdb.connect(
        database=":memory:",
        config={"enable_external_access": "false"}
    )

    try:
        # Register uploaded DataFrame as a DuckDB table
        connection.register("uploaded_data", df)

        # Validate SQL statements
        statements = connection.extract_statements(sql_query)

        if len(statements) != 1:
            raise ValueError("Only one SQL statement is allowed.")

        if statements[0].type != duckdb.StatementType.SELECT:
            raise ValueError("Only SELECT queries are allowed.")

        # Execute query
        result = connection.execute(sql_query).df()

        return result

    finally:
        connection.close()
