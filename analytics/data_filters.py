
import pandas as pd
from pathlib import Path


def filter_activity_data(
    df,
    start_date=None,
    end_date=None,
    selected_developers=None,
    selected_event_types=None
):
    """
    Filter developer activity records by date, developer and event type.
    """

    filtered_df = df.copy()

    # Convert timestamps into datetime format
    filtered_df["timestamp"] = pd.to_datetime(
        filtered_df["timestamp"],
        errors="coerce"
    )

    # Remove records with invalid timestamps
    filtered_df = filtered_df.dropna(subset=["timestamp"])

    # Date filtering
    if start_date is not None:
        start_date = pd.to_datetime(start_date).date()
        filtered_df = filtered_df[
            filtered_df["timestamp"].dt.date >= start_date
        ]

    if end_date is not None:
        end_date = pd.to_datetime(end_date).date()
        filtered_df = filtered_df[
            filtered_df["timestamp"].dt.date <= end_date
        ]

    # Developer filtering
    if selected_developers:
        filtered_df = filtered_df[
            filtered_df["developer"].isin(selected_developers)
        ]

    # Activity type filtering
    if selected_event_types:
        filtered_df = filtered_df[
            filtered_df["event_type"].isin(selected_event_types)
        ]

    return filtered_df.reset_index(drop=True)


def get_filter_options(df):
    """Return available developers and activity types."""

    developers = sorted(df["developer"].dropna().unique().tolist())

    event_types = sorted(df["event_type"].dropna().unique().tolist())

    return developers, event_types


if __name__ == "__main__":

    csv_path = Path(__file__).resolve().parent.parent / "data" / "activity_log.csv"

    df = pd.read_csv(csv_path)

    developers, event_types = get_filter_options(df)

    print("\nAVAILABLE DEVELOPERS:")
    print(developers)

    print("\nAVAILABLE ACTIVITY TYPES:")
    print(event_types)

    filtered_df = filter_activity_data(
        df,
        selected_developers=[developers[0]],
        selected_event_types=event_types
    )

    print("\nFILTER TEST RESULT")
    print("Selected Developer:", developers[0])
    print("Total Records:", len(filtered_df))
    print(filtered_df.head())
