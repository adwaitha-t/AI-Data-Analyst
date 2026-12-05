
import streamlit as st
import pandas as pd
from tools.ai_engine import ask_openai

st.set_page_config(page_title="AI Data Analyzer")

st.title("AI Data Analyzer")

uploaded_file = st.file_uploader(
    "Upload your CSV dataset",
    type=["csv"]
)

if uploaded_file is not None:

    df = pd.read_csv(uploaded_file)

    st.subheader("Dataset Preview")
    st.dataframe(df.head())

    question = st.text_input(
        "Ask a question about your dataset"
    )

    if st.button("Ask AI") and question:

        dataset_info = df.dtypes.to_string()

        try:
            with st.spinner("Gemini is analyzing..."):

                answer = ask_openai(
                    question,
                    dataset_info
                )

            st.subheader("AI Response")
            st.write(answer)

        except Exception as e:
            st.error(f"AI Error: {e}")

