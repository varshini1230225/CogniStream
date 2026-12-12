
import csv
from pathlib import Path
from collections import defaultdict

from analytics.context_switching import calculate_context_switching_tax
from analytics.flow_state import calculate_flow_state


DATA_FILE = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "activity_log.csv"
)


def load_team_data():

    if not DATA_FILE.exists():
        raise FileNotFoundError(
            f"Activity dataset not found: {DATA_FILE}"
        )

    with open(
        DATA_FILE,
        "r",
        newline="",
        encoding="utf-8"
    ) as file:

        reader = csv.DictReader(file)
        return list(reader)


def calculate_team_analytics(records=None, developers=None):

    if records is None:
        records = load_team_data()

    developer_records = defaultdict(list)

    for record in records:

        developer = record["developer"]

        if developers is not None and developer not in developers:
            continue

        developer_records[developer].append(record)

    if developers is not None:
        for developer in developers:
            developer_records[developer]

    context_results = calculate_context_switching_tax(
        records=records,
        developers=developers
    )

    flow_results = calculate_flow_state(
        records=records,
        developers=developers
    )

    team_results = []

    total_team_activity = 0
    total_team_coding = 0
    total_team_interruptions = 0
    total_team_switches = 0
    total_team_slack_events = 0

    for developer, dev_records in sorted(developer_records.items()):

        total_time = sum(
            float(record["duration_minutes"])
            for record in dev_records
        )

        coding_time = sum(
            float(record["duration_minutes"])
            for record in dev_records
            if record["event_type"].lower() == "coding"
        )

        slack_events = sum(
            1 for record in dev_records
            if record["application"].lower() == "slack"
        )

        interruption_events = context_results[developer][
            "interruption_events"
        ]

        application_switches = context_results[developer][
            "context_switches"
        ]

        context_tax = context_results[developer][
            "estimated_context_switching_tax"
        ]

        flow_score = flow_results[developer]["flow_score"]

        flow_time = flow_results[developer]["estimated_flow_time"]

        focus_score = (
            coding_time / total_time * 100
            if total_time > 0 else 0
        )

        developer_result = {
            "developer": developer,
            "total_activity_time": round(total_time, 2),
            "coding_time": round(coding_time, 2),
            "focus_score": round(focus_score, 2),
            "flow_score": round(flow_score, 2),
            "estimated_flow_time": flow_time,
            "slack_events": slack_events,
            "interruption_events": interruption_events,
            "application_switches": application_switches,
            "estimated_context_switching_tax": context_tax
        }

        team_results.append(developer_result)

        total_team_activity += total_time
        total_team_coding += coding_time
        total_team_interruptions += interruption_events
        total_team_switches += application_switches
        total_team_slack_events += slack_events

    developer_count = len(team_results)

    if developer_count == 0:
        return {
            "team_summary": {},
            "developer_comparison": [],
            "highlights": {}
        }

    average_focus = sum(
        item["focus_score"] for item in team_results
    ) / developer_count

    average_flow = sum(
        item["flow_score"] for item in team_results
    ) / developer_count

    average_context_tax = sum(
        item["estimated_context_switching_tax"]
        for item in team_results
    ) / developer_count

    average_interruptions = (
        total_team_interruptions / developer_count
    )

    average_switches = (
        total_team_switches / developer_count
    )

    team_focus_score = (
        total_team_coding / total_team_activity * 100
        if total_team_activity > 0 else 0
    )

    highest_focus = max(
        team_results,
        key=lambda item: item["focus_score"]
    )

    highest_flow = max(
        team_results,
        key=lambda item: item["flow_score"]
    )

    highest_context_tax = max(
        team_results,
        key=lambda item: item[
            "estimated_context_switching_tax"
        ]
    )

    most_interruptions = max(
        team_results,
        key=lambda item: item["interruption_events"]
    )

    most_switches = max(
        team_results,
        key=lambda item: item["application_switches"]
    )

    team_summary = {
        "total_developers": developer_count,
        "total_activity_time": round(total_team_activity, 2),
        "total_coding_time": round(total_team_coding, 2),
        "team_focus_score": round(team_focus_score, 2),
        "average_focus_score": round(average_focus, 2),
        "average_flow_score": round(average_flow, 2),
        "total_slack_events": total_team_slack_events,
        "total_interruption_events": total_team_interruptions,
        "average_interruption_events": round(
            average_interruptions, 2
        ),
        "total_application_switches": total_team_switches,
        "average_application_switches": round(
            average_switches, 2
        ),
        "average_context_switching_tax": round(
            average_context_tax, 2
        )
    }

    highlights = {
        "highest_focus_developer": highest_focus["developer"],
        "highest_focus_score": highest_focus["focus_score"],
        "highest_flow_developer": highest_flow["developer"],
        "highest_flow_score": highest_flow["flow_score"],
        "highest_context_tax_developer": highest_context_tax["developer"],
        "highest_context_tax": highest_context_tax[
            "estimated_context_switching_tax"
        ],
        "most_interruptions_developer": most_interruptions["developer"],
        "most_interruptions": most_interruptions[
            "interruption_events"
        ],
        "most_switches_developer": most_switches["developer"],
        "most_switches": most_switches["application_switches"]
    }

    return {
        "team_summary": team_summary,
        "developer_comparison": team_results,
        "highlights": highlights
    }


def print_team_report():

    results = calculate_team_analytics()

    summary = results["team_summary"]
    highlights = results["highlights"]

    print("\n" + "=" * 65)
    print("COGNISTREAM - ADVANCED TEAM ANALYTICS REPORT")
    print("=" * 65)

    print("\nTEAM OVERVIEW")
    print("-" * 65)

    for key, value in summary.items():
        print(f"{key.replace('_', ' ').title()}: {value}")

    print("\nDEVELOPER COMPARISON")
    print("-" * 65)

    for item in results["developer_comparison"]:

        print(f"\nDeveloper: {item['developer']}")

        print(f"Focus Score: {item['focus_score']}%")
        print(f"Flow Score: {item['flow_score']}%")
        print(f"Coding Time: {item['coding_time']} minutes")
        print(f"Interruption Events: {item['interruption_events']}")
        print(f"Application Switches: {item['application_switches']}")

        print(
            "Estimated Context Tax: "
            f"{item['estimated_context_switching_tax']} minutes"
        )

    print("\nTEAM HIGHLIGHTS")
    print("-" * 65)

    for key, value in highlights.items():
        print(f"{key.replace('_', ' ').title()}: {value}")

    print("\n" + "=" * 65)
    print("TEAM ANALYTICS COMPLETED!")
    print("=" * 65)

    print(
        "\nNote: Team metrics are activity-based estimates. "
        "They do not directly measure developer wellbeing or actual "
        "mental workload."
    )


if __name__ == "__main__":
    print_team_report()
