
import csv
from pathlib import Path

from analytics.context_switching import calculate_context_switching_tax
from analytics.flow_state import calculate_flow_state


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = BASE_DIR / "data" / "activity_log.csv"


def load_activity_data():

    with open(DATA_FILE, "r", encoding="utf-8") as file:
        records = list(csv.DictReader(file))

    return records


def calculate_team_metrics(records=None, developers=None):

    if records is None:
        records = load_activity_data()

    developer_names = sorted(
        set(record["developer"] for record in records)
    )

    if developers is not None:
        developer_names = sorted(set(developers))

    team_metrics = {}

    for developer in developer_names:

        developer_records = [
            record for record in records
            if record["developer"] == developer
        ]

        total_time = sum(
            float(record["duration_minutes"])
            for record in developer_records
        )

        coding_time = sum(
            float(record["duration_minutes"])
            for record in developer_records
            if record["event_type"] == "coding"
        )

        focus_score = (
            coding_time / total_time * 100
            if total_time else 0
        )

        team_metrics[developer] = {
            "total_time": total_time,
            "coding_time": coding_time,
            "focus_score": round(focus_score, 2)
        }

    return team_metrics


def generate_productivity_insights(records=None, developers=None):

    if records is None:
        records = load_activity_data()

    team_metrics = calculate_team_metrics(
        records=records,
        developers=developers
    )

    context_results = calculate_context_switching_tax(
        records=records,
        developers=developers
    )

    flow_results = calculate_flow_state(
        records=records,
        developers=developers
    )

    developer_names = list(team_metrics.keys())

    insights = []

    # Stop safely if no developers have activity records
    if not developer_names:
        return insights

    # ----------------------------------------------
    # TEAM-LEVEL INSIGHTS
    # ----------------------------------------------

    highest_flow = max(
        developer_names,
        key=lambda d: flow_results[d]["flow_score"]
    )

    lowest_flow = min(
        developer_names,
        key=lambda d: flow_results[d]["flow_score"]
    )

    highest_context_tax = max(
        developer_names,
        key=lambda d: context_results[d][
            "estimated_context_switching_tax"
        ]
    )

    most_switches = max(
        developer_names,
        key=lambda d: context_results[d]["context_switches"]
    )

    highest_coding_time = max(
        developer_names,
        key=lambda d: team_metrics[d]["coding_time"]
    )

    insights.append({
        "category": "Flow-State",
        "title": "Highest Estimated Flow Score",
        "developer": highest_flow,
        "description": (
            f"{highest_flow} has the highest estimated flow score "
            f"of {flow_results[highest_flow]['flow_score']}%."
        ),
        "recommendation": (
            "Study the activity patterns associated with this "
            "developer's longer coding sessions."
        )
    })

    insights.append({
        "category": "Flow-State",
        "title": "Lowest Estimated Flow Score",
        "developer": lowest_flow,
        "description": (
            f"{lowest_flow} has the lowest estimated flow score "
            f"of {flow_results[lowest_flow]['flow_score']}%."
        ),
        "recommendation": (
            "Review interruption patterns and explore ways to "
            "create longer uninterrupted coding periods."
        )
    })

    insights.append({
        "category": "Context Switching",
        "title": "Highest Estimated Context-Switching Tax",
        "developer": highest_context_tax,
        "description": (
            f"{highest_context_tax} has an estimated "
            f"context-switching tax of "
            f"{context_results[highest_context_tax]['estimated_context_switching_tax']} minutes."
        ),
        "recommendation": (
            "Review interruption frequency and duration to "
            "identify opportunities to reduce disruptions."
        )
    })

    insights.append({
        "category": "Context Switching",
        "title": "Most Application Switches",
        "developer": most_switches,
        "description": (
            f"{most_switches} has the highest number of "
            f"application switches: "
            f"{context_results[most_switches]['context_switches']}."
        ),
        "recommendation": (
            "Review frequent application changes and consider "
            "grouping similar tasks where practical."
        )
    })

    insights.append({
        "category": "Coding Activity",
        "title": "Highest Coding Time",
        "developer": highest_coding_time,
        "description": (
            f"{highest_coding_time} recorded the highest coding "
            f"time: {team_metrics[highest_coding_time]['coding_time']} minutes."
        ),
        "recommendation": (
            "Compare coding time with flow score and interruption "
            "patterns rather than using coding time alone as a "
            "productivity measure."
        )
    })

    # ----------------------------------------------
    # DEVELOPER-LEVEL INSIGHTS
    # ----------------------------------------------

    average_flow = sum(
        flow_results[d]["flow_score"]
        for d in developer_names
    ) / len(developer_names)

    average_context_tax = sum(
        context_results[d]["estimated_context_switching_tax"]
        for d in developer_names
    ) / len(developer_names)

    for developer in developer_names:

        flow_score = flow_results[developer]["flow_score"]

        context_tax = context_results[developer][
            "estimated_context_switching_tax"
        ]

        if flow_score < average_flow:

            insights.append({
                "category": "Improvement Opportunity",
                "title": f"{developer}: Flow Score Below Team Average",
                "developer": developer,
                "description": (
                    f"{developer}'s estimated flow score is "
                    f"{flow_score}%, below the team average "
                    f"of {average_flow:.2f}%."
                ),
                "recommendation": (
                    "Review coding-session patterns and interruption "
                    "records to identify possible improvements."
                )
            })

        if context_tax > average_context_tax:

            insights.append({
                "category": "Improvement Opportunity",
                "title": f"{developer}: Higher Estimated Context Tax",
                "developer": developer,
                "description": (
                    f"{developer}'s estimated context-switching tax "
                    f"is {context_tax} minutes, above the team "
                    f"average of {average_context_tax:.2f} minutes."
                ),
                "recommendation": (
                    "Investigate interruption events and consider "
                    "reducing avoidable disruptions."
                )
            })

    return insights


if __name__ == "__main__":

    results = generate_productivity_insights()

    print("\nCOGNISTREAM PRODUCTIVITY INSIGHTS")
    print("=" * 55)

    if not results:
        print("No activity data available.")
    else:
        for index, insight in enumerate(results, start=1):

            print(f"\nINSIGHT {index}")
            print("-" * 55)

            print("Category:", insight["category"])
            print("Title:", insight["title"])
            print("Developer:", insight["developer"])
            print("Observation:", insight["description"])
            print("Recommendation:", insight["recommendation"])
