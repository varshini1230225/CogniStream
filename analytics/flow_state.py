
import csv
from pathlib import Path
from collections import defaultdict

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = BASE_DIR / "data" / "activity_log.csv"

FLOW_THRESHOLD = 25


def load_data():

    with open(DATA_FILE, "r", encoding="utf-8") as file:
        records = list(csv.DictReader(file))

    for record in records:
        record["duration_minutes"] = float(
            record["duration_minutes"]
        )

    return records


def calculate_flow_state(records=None, developers=None):
    """
    Calculate estimated flow-state metrics.

    records:
        Optional filtered list of activity dictionaries.
        If omitted, the complete CSV dataset is loaded.

    developers:
        Optional list of developer names to include.
    """

    if records is None:
        records = load_data()

    developer_data = defaultdict(list)

    for record in records:

        developer = record["developer"]

        if developers is not None and developer not in developers:
            continue

        developer_data[developer].append(record)

    if developers is not None:
        for developer in developers:
            developer_data[developer]

    results = {}

    for developer, activities in developer_data.items():

        activities.sort(key=lambda x: x["timestamp"])

        coding_sessions = []
        current_session = 0

        total_coding_time = 0

        for activity in activities:

            is_coding = (
                activity["event_type"] == "coding"
                and activity["application"] == "VS Code"
            )

            if is_coding:

                duration = float(activity["duration_minutes"])

                current_session += duration
                total_coding_time += duration

            else:

                if current_session > 0:
                    coding_sessions.append(current_session)

                current_session = 0

        # Save the final coding session
        if current_session > 0:
            coding_sessions.append(current_session)

        # Identify estimated flow sessions
        flow_sessions = [
            session
            for session in coding_sessions
            if session >= FLOW_THRESHOLD
        ]

        estimated_flow_time = sum(flow_sessions)

        longest_session = (
            max(coding_sessions)
            if coding_sessions else 0
        )

        flow_score = (
            estimated_flow_time / total_coding_time * 100
            if total_coding_time else 0
        )

        results[developer] = {
            "total_coding_time": total_coding_time,
            "total_coding_sessions": len(coding_sessions),
            "flow_sessions": len(flow_sessions),
            "estimated_flow_time": estimated_flow_time,
            "longest_coding_session": longest_session,
            "flow_score": round(flow_score, 2)
        }

    return results


if __name__ == "__main__":

    results = calculate_flow_state()

    print("\nDEVELOPER FLOW-STATE REPORT")
    print("=" * 45)

    for developer, metrics in results.items():

        print(f"\n{developer}")

        for metric, value in metrics.items():

            print(f"{metric}: {value}")
