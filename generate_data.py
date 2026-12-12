
import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

random.seed(42)

# Project data directory
DATA_DIR = Path(__file__).parent / "data"
DATA_DIR.mkdir(exist_ok=True)

FILE_PATH = DATA_DIR / "activity_log.csv"

developers = [
    "Developer A",
    "Developer B",
    "Developer C"
]

applications = [
    "VS Code",
    "Slack",
    "Browser",
    "Jira",
    "Terminal"
]

events = []

start_time = datetime(2026, 12, 10, 9, 0)

for developer in developers:

    current_time = start_time

    for i in range(100):

        app = random.choices(
            applications,
            weights=[55, 18, 12, 8, 7]
        )[0]

        if app == "Slack":
            event_type = "interruption"
        elif app == "VS Code":
            event_type = "coding"
        elif app == "Jira":
            event_type = "task_review"
        elif app == "Terminal":
            event_type = "development"
        else:
            event_type = "research"

        duration = random.randint(2, 15)

        events.append({
            "timestamp": current_time.strftime(
                "%Y-%m-%d %H:%M:%S"
            ),
            "developer": developer,
            "application": app,
            "event_type": event_type,
            "duration_minutes": duration
        })

        current_time += timedelta(minutes=duration)

# Save dataset
with open(FILE_PATH, "w", newline="", encoding="utf-8") as file:

    writer = csv.DictWriter(
        file,
        fieldnames=[
            "timestamp",
            "developer",
            "application",
            "event_type",
            "duration_minutes"
        ]
    )

    writer.writeheader()
    writer.writerows(events)

print("Developer activity dataset created!")
print("Total records:", len(events))
print("Saved at:", FILE_PATH)
