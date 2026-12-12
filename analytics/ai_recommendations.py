
from analytics.context_switching import calculate_context_switching_tax
from analytics.flow_state import calculate_flow_state
from analytics.cognitive_load import calculate_cognitive_load


MIN_ACTIVITY_MINUTES = 60


def generate_ai_recommendations(records=None, developers=None):

    context_results = calculate_context_switching_tax(
        records=records,
        developers=developers
    )

    flow_results = calculate_flow_state(
        records=records,
        developers=developers
    )

    cognitive_results = calculate_cognitive_load(
        records=records,
        developers=developers
    )

    developer_names = sorted(flow_results.keys())

    if not developer_names:
        return []

    recommendations = []

    average_flow = sum(
        flow_results[d]["flow_score"]
        for d in developer_names
    ) / len(developer_names)

    average_switches = sum(
        context_results[d]["context_switches"]
        for d in developer_names
    ) / len(developer_names)

    average_interruptions = sum(
        context_results[d]["interruption_events"]
        for d in developer_names
    ) / len(developer_names)

    average_context_tax = sum(
        context_results[d]["estimated_context_switching_tax"]
        for d in developer_names
    ) / len(developer_names)

    # Select the most recent cognitive-load record with
    # at least 60 minutes of recorded activity.

    latest_load = {}

    for developer in developer_names:

        developer_records = [
            item for item in cognitive_results
            if item["developer"] == developer
        ]

        if not developer_records:
            continue

        eligible_records = [
            item for item in developer_records
            if item["total_activity_time"] >= MIN_ACTIVITY_MINUTES
        ]

        if eligible_records:

            latest_load[developer] = max(
                eligible_records,
                key=lambda item: item["date"]
            )

        else:

            latest_load[developer] = max(
                developer_records,
                key=lambda item: item["date"]
            )

    for developer in developer_names:

        flow_score = flow_results[developer]["flow_score"]

        context_tax = context_results[developer][
            "estimated_context_switching_tax"
        ]

        interruptions = context_results[developer][
            "interruption_events"
        ]

        switches = context_results[developer]["context_switches"]

        developer_recommendations = []

        # 1. Focus analysis

        if flow_score < average_flow:

            developer_recommendations.append({
                "category": "Focus Improvement",
                "priority": "High",
                "observation": (
                    f"Flow score is {flow_score:.2f}%, "
                    f"below the team average of {average_flow:.2f}%."
                ),
                "recommendation": (
                    "Try scheduling uninterrupted coding sessions. "
                    "Protect dedicated focus periods from unnecessary "
                    "notifications and meetings."
                )
            })

        else:

            developer_recommendations.append({
                "category": "Focus Maintenance",
                "priority": "Low",
                "observation": (
                    f"Flow score is {flow_score:.2f}%, "
                    "at or above the team average."
                ),
                "recommendation": (
                    "Continue maintaining focused coding sessions "
                    "and monitor whether this pattern remains consistent."
                )
            })

        # 2. Interruption analysis

        if interruptions > average_interruptions:

            developer_recommendations.append({
                "category": "Interruption Reduction",
                "priority": "High",
                "observation": (
                    f"{interruptions} interruption events were recorded, "
                    f"above the team average of {average_interruptions:.1f}."
                ),
                "recommendation": (
                    "Consider batching notifications and checking messages "
                    "at planned intervals instead of continuously."
                )
            })

        else:

            developer_recommendations.append({
                "category": "Interruption Management",
                "priority": "Low",
                "observation": (
                    f"{interruptions} interruption events were recorded."
                ),
                "recommendation": (
                    "Continue monitoring interruptions and avoid "
                    "unnecessary notification checks."
                )
            })

        # 3. Application switching analysis

        if switches > average_switches:

            developer_recommendations.append({
                "category": "Context-Switching Reduction",
                "priority": "High",
                "observation": (
                    f"{switches} application switches were recorded, "
                    f"above the team average of {average_switches:.1f}."
                ),
                "recommendation": (
                    "Group similar tasks together and reduce unnecessary "
                    "movement between applications."
                )
            })

        # 4. Context-switching tax analysis

        if context_tax > average_context_tax:

            developer_recommendations.append({
                "category": "Time Management",
                "priority": "High",
                "observation": (
                    f"Estimated context-switching tax is {context_tax} "
                    f"minutes, above the team average of "
                    f"{average_context_tax:.1f} minutes."
                ),
                "recommendation": (
                    "Review interruption patterns and identify activities "
                    "that can be grouped or scheduled more efficiently."
                )
            })

        # 5. Cognitive-load analysis

        if developer in latest_load:

            load = latest_load[developer]

            if load["total_activity_time"] < MIN_ACTIVITY_MINUTES:

                developer_recommendations.append({
                    "category": "Cognitive Load Monitoring",
                    "priority": "Low",
                    "observation": (
                        f"Only {load['total_activity_time']:.0f} minutes "
                        f"of activity were recorded on {load['date']}. "
                        "There is insufficient activity for a reliable "
                        "workload interpretation."
                    ),
                    "recommendation": (
                        "Collect more activity records before interpreting "
                        "the cognitive-load score."
                    )
                })

            else:

                score = load["cognitive_load_score"]
                level = load["cognitive_load_level"]

                if level == "High":

                    developer_recommendations.append({
                        "category": "Cognitive Load Management",
                        "priority": "High",
                        "observation": (
                            f"Estimated cognitive load is {score:.2f}/100 "
                            f"({level}) on {load['date']}."
                        ),
                        "recommendation": (
                            "Review recorded interruption and application "
                            "switching patterns. Consider short breaks "
                            "and structured task scheduling."
                        )
                    })

                elif level == "Moderate":

                    developer_recommendations.append({
                        "category": "Cognitive Load Monitoring",
                        "priority": "Medium",
                        "observation": (
                            f"Estimated cognitive load is {score:.2f}/100 "
                            f"({level}) on {load['date']}."
                        ),
                        "recommendation": (
                            "Monitor workload indicators and maintain "
                            "a balanced distribution of coding and "
                            "other tasks."
                        )
                    })

                else:

                    developer_recommendations.append({
                        "category": "Cognitive Load Monitoring",
                        "priority": "Low",
                        "observation": (
                            f"Estimated cognitive load is {score:.2f}/100 "
                            f"({level}) on {load['date']}."
                        ),
                        "recommendation": (
                            "Continue monitoring activity patterns. "
                            "A low estimated score does not necessarily "
                            "mean low mental workload."
                        )
                    })

        recommendations.append({
            "developer": developer,
            "recommendations": developer_recommendations
        })

    return recommendations


if __name__ == "__main__":

    report = generate_ai_recommendations()

    print("\nCOGNISTREAM AI RECOMMENDATION REPORT")
    print("=" * 65)

    if not report:
        print("No recommendations available.")

    for developer_report in report:

        print(f"\nDeveloper: {developer_report['developer']}")
        print("-" * 55)

        for index, item in enumerate(
            developer_report["recommendations"],
            start=1
        ):

            print(f"\nRecommendation {index}")
            print(f"Category: {item['category']}")
            print(f"Priority: {item['priority']}")
            print(f"Observation: {item['observation']}")
            print(f"Suggestion: {item['recommendation']}")
