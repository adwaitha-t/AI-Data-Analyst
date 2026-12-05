
import streamlit as st
import pandas as pd

from tools.data_cleaning import clean_dataset
from tools.agent import run_agent
from tools.visualization import create_visualization


st.set_page_config(
    page_title="AI Data Analyzer",
    page_icon="📊",
    layout="wide"
)

st.title("📊 AI Data Analyzer")
st.write("Upload a CSV or Excel file to analyze your data.")


uploaded_file = st.file_uploader(
    "Choose your dataset",
    type=["csv", "xlsx"]
)


if uploaded_file is not None:

    # Load dataset
    try:
        if uploaded_file.name.endswith(".csv"):
            df = pd.read_csv(uploaded_file)
        else:
            df = pd.read_excel(uploaded_file)

    except Exception as e:
        st.error(f"Error reading file: {e}")
        st.stop()

    st.success("File uploaded successfully!")

    # Dataset overview
    st.subheader("Dataset Overview")

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Rows", df.shape[0])
    col2.metric("Total Columns", df.shape[1])
    col3.metric("Duplicate Rows", df.duplicated().sum())

    # Data preview
    st.subheader("Data Preview")
    st.dataframe(df.head(10), use_container_width=True)

    # Missing values
    st.subheader("Missing Values")

    missing_df = pd.DataFrame({
        "Column": df.columns,
        "Missing Values": df.isnull().sum().values
    })

    st.dataframe(missing_df, use_container_width=True)

    # Statistics
    st.subheader("Basic Statistics")

    st.dataframe(
        df.describe(include="all").transpose(),
        use_container_width=True
    )

    # Data cleaning
    st.divider()
    st.subheader("Data Cleaning")

    fill_missing = st.checkbox("Fill missing values")
    remove_duplicates = st.checkbox("Remove duplicate rows")

    if st.button("Clean Dataset"):

        cleaned_df = clean_dataset(
            df,
            fill_missing=fill_missing,
            remove_duplicates=remove_duplicates
        )

        st.success("Dataset cleaned successfully!")

        st.subheader("Cleaned Dataset Preview")
        st.dataframe(cleaned_df, use_container_width=True)

        st.write("Remaining Missing Values:")
        st.write(cleaned_df.isnull().sum())

        st.download_button(
            "Download Cleaned Dataset",
            cleaned_df.to_csv(index=False),
            file_name="cleaned_dataset.csv",
            mime="text/csv"
        )

    # Natural language to SQL
    st.divider()

    st.subheader("Ask Questions About Your Data")

    question = st.text_input(
        "Ask a question in natural language",
        placeholder="Example: Show the top 5 products by sales"
    )

    
if st.button("Generate SQL and Analyze") and question:

    try:
        with st.spinner("AI Agent is analyzing your question..."):

            response = run_agent(question, df)

        st.subheader("Agent Execution")

        st.write(
            f"SQL execution attempts: {response['attempts']}"
        )

        if response["error"]:

            st.error(
                f"Agent could not complete the analysis: "
                f"{response['error']}"
            )

        else:

            # Generated SQL
            st.subheader("Generated SQL")

            st.code(
                response["sql_query"],
                language="sql"
            )

            # Query results
            result = response["result"]

            st.subheader("Query Results")

            st.dataframe(
                result,
                use_container_width=True
            )

            # Visualization
            st.subheader("Automatic Visualization")

            fig, message = create_visualization(result)

            if fig is not None:
                st.plotly_chart(
                    fig,
                    use_container_width=True
                )
            else:
                st.info(message)

            # AI insights
            st.subheader("AI-Generated Insights")

            st.markdown(response["insights"])

            st.success("Agent analysis completed successfully!")

    except Exception as e:
        st.error(f"Agent Error: {e}")


