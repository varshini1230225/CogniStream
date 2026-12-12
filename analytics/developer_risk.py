
from analytics.context_switching import calculate_context_switching_tax
from analytics.flow_state import calculate_flow_state


def calculate_developer_risks():

    context_results = calculate_context_switching_tax()
    flow_results = calculate_flow_state()

    developers = sorted(context_results.keys())

    # Calculate team averages

    average_flow = sum(
        flow_results[d]["flow_score"]
        for d in developers
    ) / len(developers)

    average_context_tax = sum(
        context_results[d]["estimated_context_switching_tax"]
        for d in developers
    ) / len(developers)

    average_interruptions = sum(
        context_results[d]["interruption_events"]
        for d in developers
    ) / len(developers)

    average_switches = sum(
        context_results[d]["context_switches"]
        for d in developers
    ) / len(developers)

    risk_results = {}

    for developer in developers:

        flow_score = flow_results[developer]["flow_score"]

        context_tax = context_results[developer][
            "estimated_context_switching_tax"
        ]

        interruptions = context_results[developer][
            "interruption_events"
        ]

        switches = context_results[developer][
            "context_switches"
        ]

        risk_factors = []
        recommendations = []

        # ----------------------------------
        # FLOW SCORE CHECK
        # ----------------------------------

        if flow_score < average_flow:

            risk_factors.append(
                "Flow score is below the team average."
            )

            recommendations.append(
                "Review coding-session patterns and "
                "look for opportunities to protect focused work."
            )

        # ----------------------------------
        # CONTEXT-SWITCHING TAX CHECK
        # ----------------------------------

        if context_tax > average_context_tax:

            risk_factors.append(
                "Estimated context-switching tax is above the team average."
            )

            recommendations.append(
                "Review interruption frequency and identify "
                "avoidable application switching."
            )

        # ----------------------------------
        # INTERRUPTION CHECK
        # ----------------------------------

        if interruptions > average_interruptions:

            risk_factors.append(
                "Interruption events are above the team average."
            )

            recommendations.append(
                "Consider grouping notifications and reviewing "
                "unnecessary interruptions."
            )

        # ----------------------------------
        # APPLICATION SWITCH CHECK
        # ----------------------------------

        if switches > average_switches:

            risk_factors.append(
                "Application switches are above the team average."
            )

            recommendations.append(
                "Consider grouping similar activities to reduce "
                "frequent application changes."
            )

        # ----------------------------------
        # RISK SCORE
        # ----------------------------------

        risk_score = len(risk_factors)

        if risk_score >= 3:
            risk_level = "High"

        elif risk_score == 2:
            risk_level = "Medium"

        else:
            risk_level = "Low"

        # ----------------------------------
        # STORE RESULTS
        # ----------------------------------

        risk_results[developer] = {

            "risk_score": risk_score,

            "risk_level": risk_level,

            "flow_score": flow_score,

            "context_switching_tax": context_tax,

            "interruption_events": interruptions,

            "context_switches": switches,

            "risk_factors": risk_factors,

            "recommendations": recommendations
        }

    return risk_results


# --------------------------------------
# TEST THE RISK DETECTION ENGINE
# --------------------------------------

if __name__ == "__main__":

    results = calculate_developer_risks()

    print("\nCOGNISTREAM DEVELOPER RISK REPORT")

    print("=" * 55)

    for developer, result in results.items():

        print(f"\n{developer}")

        print("-" * 55)

        print("Risk Level:", result["risk_level"])

        print("Risk Score:", result["risk_score"], "/ 4")

        print("Flow Score:", result["flow_score"], "%")

        print(
            "Estimated Context-Switching Tax:",
            result["context_switching_tax"],
            "minutes"
        )

        print(
            "Interruption Events:",
            result["interruption_events"]
        )

        print(
            "Application Switches:",
            result["context_switches"]
        )

        print("\nRisk Factors:")

        if result["risk_factors"]:

            for factor in result["risk_factors"]:
                print("-", factor)

        else:

            print("- No above-average risk indicators detected.")

        print("\nRecommendations:")

        if result["recommendations"]:

            for recommendation in result["recommendations"]:
                print("-", recommendation)

        else:

            print("- Continue monitoring existing activity patterns.")
