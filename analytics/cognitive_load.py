
import csv
from pathlib import Path
from collections import defaultdict


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "data" / "activity_log.csv"


def load_activity_data():

    with open(DATA_PATH, "r", newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def calculate_cognitive_load(records=None, developers=None):

    if records is None:
        records = load_activity_data()

    daily_data = defaultdict(lambda: {
        "total_activity_time": 0,
        "coding_time": 0,
        "interruption_count": 0,
        "task_review_count": 0,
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

        if event_type == "task_review":
            daily_data[key]["task_review_count"] += 1

        developer_events[key].append({
            "timestamp": row["timestamp"],
            "application": application
        })

    # Calculate application switches
    for key, events in developer_events.items():

        events.sort(key=lambda x: x["timestamp"])

        switches = 0

        for i in range(1, len(events)):

            previous_app = events[i - 1]["application"]
            current_app = events[i]["application"]

            if previous_app != current_app:
                switches += 1

        daily_data[key]["application_switches"] = switches

    # Calculate activity indicators
    results = []

    for (developer, date), metrics in sorted(daily_data.items()):

        total_time = metrics["total_activity_time"]
        coding_time = metrics["coding_time"]

        total_hours = total_time / 60 if total_time > 0 else 0

        interruption_rate = (
            metrics["interruption_count"] / total_hours
            if total_hours > 0 else 0
        )

        switch_rate = (
            metrics["application_switches"] / total_hours
            if total_hours > 0 else 0
        )

        non_coding_ratio = (
            (total_time - coding_time) / total_time
            if total_time > 0 else 0
        )

        task_review_ratio = (
            metrics["task_review_count"] / metrics["total_events"]
            if metrics["total_events"] > 0 else 0
        )

        results.append({
            "developer": developer,
            "date": date,
            "total_activity_time": round(total_time, 2),
            "coding_time": round(coding_time, 2),
            "interruption_count": metrics["interruption_count"],
            "application_switches": metrics["application_switches"],
            "task_review_count": metrics["task_review_count"],
            "interruption_rate": round(interruption_rate, 2),
            "switch_rate": round(switch_rate, 2),
            "non_coding_ratio": round(non_coding_ratio, 3),
            "task_review_ratio": round(task_review_ratio, 3)
        })

    # Normalize indicators relative to the currently supplied dataset
    max_interruptions = max(
        (item["interruption_rate"] for item in results),
        default=0
    )

    max_switches = max(
        (item["switch_rate"] for item in results),
        default=0
    )

    for item in results:

        interruption_score = (
            item["interruption_rate"] / max_interruptions
            if max_interruptions > 0 else 0
        )

        switch_score = (
            item["switch_rate"] / max_switches
            if max_switches > 0 else 0
        )

        non_coding_score = item["non_coding_ratio"]

        task_review_score = item["task_review_ratio"]

        # Weighted estimated cognitive-load index
        load_score = (
            interruption_score * 35 +
            switch_score * 35 +
            non_coding_score * 20 +
            task_review_score * 10
        )

        load_score = round(load_score, 2)

        if load_score < 35:
            load_level = "Low"

        elif load_score < 65:
            load_level = "Moderate"

        else:
            load_level = "High"

        item["cognitive_load_score"] = load_score
        item["cognitive_load_level"] = load_level

    return results


if __name__ == "__main__":

    report = calculate_cognitive_load()

    print("\nCOGNISTREAM COGNITIVE LOAD REPORT")
    print("=" * 65)

    if not report:
        print("No activity records found.")

    for item in report:

        print(f"\nDeveloper: {item['developer']}")
        print(f"Date: {item['date']}")
        print("-" * 50)

        print(
            f"Estimated Cognitive Load: "
            f"{item['cognitive_load_score']} / 100"
        )

        print(
            f"Load Level: {item['cognitive_load_level']}"
        )

        print(
            f"Interruption Count: {item['interruption_count']}"
        )

        print(
            f"Application Switches: {item['application_switches']}"
        )

        print(
            f"Task Review Count: {item['task_review_count']}"
        )

        print(
            f"Interruption Rate: {item['interruption_rate']} per hour"
        )

        print(
            f"Application Switch Rate: {item['switch_rate']} per hour"
        )
