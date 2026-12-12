
import csv
from pathlib import Path
from collections import defaultdict


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "data" / "activity_log.csv"


def load_activity_data():

    with open(DATA_PATH, "r", newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def calculate_date_wise_analytics(records=None, developers=None):

    if records is None:
        records = load_activity_data()

    daily_data = defaultdict(lambda: {
        "total_activity_time": 0,
        "coding_time": 0,
        "interruption_count": 0,
        "application_switches": 0,
        "total_events": 0
    })

    developer_events = defaultdict(list)

    # Process activity records
    for row in records:

        developer = row["developer"]

        if developers is not None and developer not in developers:
            continue

        date = row["timestamp"][:10]
        application = row["application"]
        event_type = row["event_type"]
        duration = float(row["duration_minutes"])

        key = (developer, date)

        daily_data[key]["total_activity_time"] += duration
        daily_data[key]["total_events"] += 1

        if event_type == "coding":
            daily_data[key]["coding_time"] += duration

        if event_type == "interruption":
            daily_data[key]["interruption_count"] += 1

        developer_events[key].append({
            "timestamp": row["timestamp"],
            "application": application
        })

    # Calculate application switches for each developer and date
    for key, events in developer_events.items():

        events.sort(key=lambda x: x["timestamp"])

        switches = 0

        for i in range(1, len(events)):

            previous_app = events[i - 1]["application"]
            current_app = events[i]["application"]

            if previous_app != current_app:
                switches += 1

        daily_data[key]["application_switches"] = switches

    # Calculate daily focus score
    results = []

    for (developer, date), metrics in sorted(daily_data.items()):

        total_time = metrics["total_activity_time"]
        coding_time = metrics["coding_time"]

        focus_score = (
            coding_time / total_time * 100
            if total_time > 0 else 0
        )

        results.append({
            "developer": developer,
            "date": date,
            "total_activity_time": round(total_time, 2),
            "coding_time": round(coding_time, 2),
            "interruption_count": metrics["interruption_count"],
            "application_switches": metrics["application_switches"],
            "total_events": metrics["total_events"],
            "focus_score": round(focus_score, 2)
        })

    return results


if __name__ == "__main__":

    report = calculate_date_wise_analytics()

    print("\nCOGNISTREAM DATE-WISE ANALYTICS REPORT")
    print("=" * 60)

    if not report:
        print("No activity records found.")

    for item in report:

        print(f"\nDeveloper: {item['developer']}")
        print(f"Date: {item['date']}")
        print("-" * 45)

        print(
            f"Total Activity Time: "
            f"{item['total_activity_time']} minutes"
        )

        print(
            f"Coding Time: "
            f"{item['coding_time']} minutes"
        )

        print(
            f"Interruption Count: "
            f"{item['interruption_count']}"
        )

        print(
            f"Application Switches: "
            f"{item['application_switches']}"
        )

        print(
            f"Focus Score: "
            f"{item['focus_score']}%"
        )
