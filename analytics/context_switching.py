
import csv
from pathlib import Path
from collections import defaultdict

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = BASE_DIR / "data" / "activity_log.csv"

RECOVERY_TIME = 5


def load_data():

    with open(DATA_FILE, "r", encoding="utf-8") as file:
        records = list(csv.DictReader(file))

    for record in records:
        record["duration_minutes"] = float(
            record["duration_minutes"]
        )

    return records


def calculate_context_switching_tax(records=None, developers=None):
    """
    Calculate context-switching metrics.

    records:
        Optional list of activity dictionaries.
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

    results = {}

    if developers is not None:
        for developer in developers:
            developer_data[developer]

    for developer, activities in developer_data.items():

        activities.sort(
            key=lambda item: item["timestamp"]
        )

        total_switches = 0
        interruption_events = 0
        interruption_duration = 0

        for previous, current in zip(
            activities, activities[1:]
        ):

            if previous["application"] != current["application"]:

                total_switches += 1

                if current["application"] in ["Slack", "Email"]:

                    interruption_events += 1

                    interruption_duration += float(
                        current["duration_minutes"]
                    )

        estimated_recovery_loss = (
            interruption_events * RECOVERY_TIME
        )

        estimated_total_tax = (
            interruption_duration + estimated_recovery_loss
        )

        results[developer] = {
            "context_switches": total_switches,
            "interruption_events": interruption_events,
            "interruption_duration": interruption_duration,
            "estimated_recovery_loss": estimated_recovery_loss,
            "estimated_context_switching_tax": estimated_total_tax
        }

    return results


if __name__ == "__main__":

    results = calculate_context_switching_tax()

    print("\nCONTEXT-SWITCHING TAX REPORT")
    print("=" * 45)

    for developer, metrics in results.items():

        print(f"\n{developer}")

        for metric, value in metrics.items():

            print(f"{metric}: {value}")
