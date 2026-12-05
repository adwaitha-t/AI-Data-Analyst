
import pandas as pd


def clean_dataset(df, fill_missing=False, remove_duplicates=False):

    cleaned_df = df.copy()

    # Remove duplicate rows
    if remove_duplicates:
        cleaned_df = cleaned_df.drop_duplicates()

    # Fill missing numerical values with median
    if fill_missing:
        for column in cleaned_df.columns:

            if pd.api.types.is_numeric_dtype(cleaned_df[column]):
                cleaned_df[column] = cleaned_df[column].fillna(
                    cleaned_df[column].median()
                )

            else:
                mode_value = cleaned_df[column].mode()

                if not mode_value.empty:
                    cleaned_df[column] = cleaned_df[column].fillna(
                        mode_value[0]
                    )

    return cleaned_df
