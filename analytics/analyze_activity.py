
import csv
from pathlib import Path
from collections import Counter, defaultdict

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = BASE_DIR / "data" / "activity_log.csv"


def load_activity():
    with open(DATA_FILE, "r", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def analyze_activity():

    records = load_activity()

    developers = defaultdict(list)

    for record in records:
        record["duration_minutes"] = int(
            record["duration_minutes"]
        )
        developers[record["developer"]].append(record)

    results = {}

    for developer, activities in developers.items():

        total_time = sum(
            item["duration_minutes"] for item in activities
        )

        coding_time = sum(
            item["duration_minutes"]
            for item in activities
            if item["event_type"] == "coding"
        )

        slack_interruptions = sum(
            1 for item in activities
            if item["application"] == "Slack"
        )

        context_switches = sum(
            1 for previous, current in zip(
                activities, activities[1:]
            )
            if previous["application"] != current["application"]
        )

        average_session = (
            coding_time / max(1, len([
                item for item in activities
                if item["event_type"] == "coding"
            ]))
        )

        focus_score = round(
            (coding_time / total_time) * 100, 2
        ) if total_time else 0

        results[developer] = {
            "total_time": total_time,
            "coding_time": coding_time,
            "slack_interruptions": slack_interruptions,
            "context_switches": context_switches,
            "average_coding_event": round(average_session, 2),
            "focus_score": focus_score
        }

    return results


if __name__ == "__main__":

    results = analyze_activity()

    print("\nCOGNISTREAM ANALYTICS REPORT")
    print("=" * 45)

    for developer, metrics in results.items():

        print(f"\n{developer}")

        for metric, value in metrics.items():
            print(f"{metric}: {value}")
