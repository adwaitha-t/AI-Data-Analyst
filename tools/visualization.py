
import pandas as pd
import plotly.express as px


def create_visualization(df):

    if df.empty:
        return None, "No data available for visualization."

    numeric_columns = df.select_dtypes(
        include="number"
    ).columns.tolist()

    categorical_columns = df.select_dtypes(
        include=["object", "category", "string"]
    ).columns.tolist()

    if not numeric_columns:
        return None, "No numerical columns available for charts."

    # One categorical and one numerical column
    if categorical_columns:
        x_column = categorical_columns[0]
        y_column = numeric_columns[0]

        if df[x_column].nunique() <= 8:
            fig = px.pie(
                df,
                names=x_column,
                values=y_column,
                title=f"{y_column} Distribution by {x_column}"
            )
        else:
            fig = px.bar(
                df,
                x=x_column,
                y=y_column,
                title=f"{y_column} by {x_column}"
            )

        return fig, "Chart generated successfully."

    # Two numerical columns
    if len(numeric_columns) >= 2:
        fig = px.scatter(
            df,
            x=numeric_columns[0],
            y=numeric_columns[1],
            title="Relationship Between Numerical Variables"
        )

        return fig, "Chart generated successfully."

    return None, "Not enough columns for visualization."
