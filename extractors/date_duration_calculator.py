"""Date difference calculation module.

Computes duration between two date columns in DD-MM-YYYY format.
"""

import pandas as pd


def compute_durations(df, col1="date_1", col2="date_2"):
    """
    Compute duration between two date columns.
    
    Args:
        df: DataFrame containing date columns
        col1: Name of first date column (default: "date_1")
        col2: Name of second date column (default: "date_2")
    
    Returns:
        DataFrame with added columns:
        - duration_days: Absolute difference in days
        - duration_years: Duration in years (days/365)
    """
    # Parse dates assuming DD-MM-YYYY format
    d1 = pd.to_datetime(df[col1], dayfirst=True, errors="coerce")
    d2 = pd.to_datetime(df[col2], dayfirst=True, errors="coerce")

    # Calculate absolute time difference
    td = (d2 - d1).abs()

    # Add duration columns to dataframe
    result_df = df.copy()
    result_df["duration_days"] = td.dt.days
    result_df["duration_years"] = result_df["duration_days"] / 365.0

    return result_df
