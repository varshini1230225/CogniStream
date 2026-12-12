
import csv
from pathlib import Path
from collections import defaultdict
from datetime import datetime

# Project configuration
DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "activity_log.csv"

SLACK_REDUCTION = 0.30
APP_SWITCH_REDUCTION = 0.20
RECOVERY_MINUTES_PER_SWITCH = 5


def load_activity_data():
    if not DATA_FILE.exists():
        raise FileNotFoundError(f"Dataset not found: {DATA_FILE}")

    with open(DATA_FILE, "r", newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def calculate_metrics(records):
    records = sorted(
        records,
        key=lambda row: row["timestamp"]
    )

    total_time = sum(float(row["duration_minutes"]) for row in records)

    coding_time = sum(
        float(row["duration_minutes"])
        for row in records
        if row["event_type"].lower() == "coding"
        and row["application"].lower() == "vs code"
    )

    slack_records = [
        row for row in records
        if row["application"].lower() == "slack"
    ]

    slack_events = len(slack_records)

    slack_duration = sum(
        float(row["duration_minutes"])
        for row in slack_records
    )

    application_switches = sum(
        1 for previous, current in zip(records, records[1:])
        if previous["application"] != current["application"]
    )

    focus_score = (
        (coding_time / total_time) * 100
        if total_time > 0 else 0
    )

    return {
        "total_time": total_time,
        "coding_time": coding_time,
        "slack_events": slack_events,
        "slack_duration": slack_duration,
        "application_switches": application_switches,
        "focus_score": focus_score
    }


def simulate_changes(metrics):
    # Scenario 1: Reduce Slack interruptions by 30%
    reduced_slack_events = round(
        metrics["slack_events"] * SLACK_REDUCTION
    )

    recovered_slack_time = (
        metrics["slack_duration"] * SLACK_REDUCTION
    )

    # This is an opportunity estimate, not actual coding time.
    potential_focus_time = (
        metrics["coding_time"] + recovered_slack_time
    )

    potential_focus_score = (
        min(
            (potential_focus_time / metrics["total_time"]) * 100,
            100
        )
        if metrics["total_time"] > 0 else 0
    )

    # Scenario 2: Reduce application switches by 20%
    avoided_switches = round(
        metrics["application_switches"] * APP_SWITCH_REDUCTION
    )

    estimated_switch_recovery_saved = (
        avoided_switches * RECOVERY_MINUTES_PER_SWITCH
    )

    return {
        "reduced_slack_events": reduced_slack_events,
        "recovered_slack_time": recovered_slack_time,
        "potential_focus_time": potential_focus_time,
        "potential_focus_score": potential_focus_score,
        "avoided_switches": avoided_switches,
        "estimated_switch_recovery_saved": estimated_switch_recovery_saved
    }


def run_simulation():
    records = load_activity_data()

    developers = defaultdict(list)

    for record in records:
        developers[record["developer"]].append(record)

    print("\n" + "=" * 65)
    print("COGNISTREAM - WHAT-IF SIMULATION REPORT")
    print("=" * 65)

    for developer, developer_records in sorted(developers.items()):
        baseline = calculate_metrics(developer_records)
        simulation = simulate_changes(baseline)

        print(f"\nDeveloper: {developer}")
        print("-" * 65)

        print("\nCURRENT ACTIVITY")
        print(f"Total Activity Time: {baseline['total_time']:.1f} minutes")
        print(f"Coding Time: {baseline['coding_time']:.1f} minutes")
        print(f"Slack Events: {baseline['slack_events']}")
        print(f"Application Switches: {baseline['application_switches']}")
        print(f"Current Focus Score: {baseline['focus_score']:.2f}%")

        print("\nSCENARIO 1: 30% REDUCTION IN SLACK INTERRUPTIONS")
        print(f"Estimated Slack Events Reduced: {simulation['reduced_slack_events']}")
        print(f"Potential Time Recovered: {simulation['recovered_slack_time']:.1f} minutes")
        print(f"Potential Focus Time: {simulation['potential_focus_time']:.1f} minutes")
        print(f"Potential Focus Opportunity Score: {simulation['potential_focus_score']:.2f}%")

        print("\nSCENARIO 2: 20% REDUCTION IN APPLICATION SWITCHES")
        print(f"Estimated Switches Avoided: {simulation['avoided_switches']}")
        print(
            "Estimated Recovery Time Saved: "
            f"{simulation['estimated_switch_recovery_saved']} minutes"
        )

        print("\n" + "-" * 65)

    print("\nSIMULATION COMPLETED!")
    print("\nNote:")
    print("- Results are estimates based on simulated activity data.")
    print("- Five minutes per avoided application switch is an assumption.")
    print("- Recovered Slack time is treated as potential focus time,")
    print("  not confirmed additional coding time.")
    print("- Actual flow-state changes require session-level analysis.")


if __name__ == "__main__":
    run_simulation()
