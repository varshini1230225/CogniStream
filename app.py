
import streamlit as st
import plotly.express as px
import pandas as pd
import csv
from pathlib import Path

from analytics.context_switching import calculate_context_switching_tax
from analytics.flow_state import calculate_flow_state
from analytics.productivity_insights import generate_productivity_insights
from analytics.date_wise import calculate_date_wise_analytics
from analytics.cognitive_load import calculate_cognitive_load
from analytics.ai_recommendations import generate_ai_recommendations
from analytics.team_analytics import calculate_team_analytics


# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="CogniStream | Developer Analytics",
    page_icon="🧠",
    layout="wide"
)


# ==================================================
# CUSTOM STYLING
# ==================================================

st.markdown("""
<style>
.stApp {
    background-color: #101827;
    color: #F8FAFC;
}
.stApp p, .stApp label, .stApp li, .stApp span,
.stApp .stMarkdown {
    color: #F8FAFC;
}
h1, h2, h3, h4, h5, h6 {
    color: #FFFFFF !important;
}
[data-testid="stSidebar"] {
    background-color: #243247;
}
[data-testid="stSidebar"] * {
    color: #FFFFFF !important;
}
[data-testid="stMetric"] {
    background-color: #1E293B;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #334155;
}
[data-testid="stMetricLabel"] {
    color: #CBD5E1 !important;
}
[data-testid="stMetricValue"] {
    color: #FFFFFF !important;
}
[data-testid="stMetricDelta"] {
    color: #E2E8F0 !important;
}
[data-testid="stAlert"] {
    background-color: #1E293B !important;
    border: 1px solid #475569 !important;
    border-radius: 10px;
}
[data-testid="stAlert"] p,
[data-testid="stAlert"] div,
[data-testid="stAlert"] span {
    color: #FFFFFF !important;
}
[data-testid="stExpander"] {
    background-color: #1E293B;
    border: 1px solid #334155;
    border-radius: 10px;
}
[data-testid="stExpander"] summary,
[data-testid="stExpander"] summary span,
[data-testid="stExpander"] summary p {
    color: #FFFFFF !important;
}
[data-testid="stExpander"] [data-testid="stMarkdownContainer"] p {
    color: #F8FAFC !important;
}
.stButton button {
    background-color: #334155;
    color: #FFFFFF !important;
    border: 1px solid #64748B;
    border-radius: 8px;
}
.stButton button:hover {
    background-color: #475569;
    color: #FFFFFF !important;
}
.stSelectbox label {
    color: #FFFFFF !important;
}
[data-baseweb="select"] {
    background-color: #1E293B !important;
}
[data-baseweb="select"] * {
    color: #FFFFFF !important;
}
.stTextInput input, .stNumberInput input,
.stTextArea textarea {
    background-color: #1E293B !important;
    color: #FFFFFF !important;
}
[data-testid="stDataFrame"], [data-testid="stTable"] {
    background-color: #1E293B;
}
.stCaption, [data-testid="stCaptionContainer"] {
    color: #CBD5E1 !important;
}
hr {
    border-color: #334155;
}
a {
    color: #7DD3FC !important;
}
</style>
""", unsafe_allow_html=True)


# ==================================================
# LOAD DATA
# ==================================================

DATA_PATH = Path("data/activity_log.csv")


@st.cache_data
def load_activity_data():
    with open(DATA_PATH, "r", newline="", encoding="utf-8") as file:
        records = list(csv.DictReader(file))

    data = pd.DataFrame(records)

    data["duration_minutes"] = pd.to_numeric(
        data["duration_minutes"], errors="coerce"
    ).fillna(0)

    data["timestamp"] = pd.to_datetime(
        data["timestamp"], errors="coerce"
    )

    return data


df = load_activity_data()

developers = sorted(df["developer"].dropna().unique().tolist())


# ==================================================
# LOAD ANALYTICS ENGINES
# ==================================================

context_results = calculate_context_switching_tax()
flow_results = calculate_flow_state()
productivity_insights = generate_productivity_insights()

daily_df = pd.DataFrame(calculate_date_wise_analytics())

if not daily_df.empty:
    daily_df["date"] = pd.to_datetime(daily_df["date"])

cognitive_df = pd.DataFrame(calculate_cognitive_load())
ai_recommendations = generate_ai_recommendations()

# Advanced team analytics engine
team_analytics = calculate_team_analytics()

team_summary = team_analytics["team_summary"]
team_comparison = pd.DataFrame(
    team_analytics["developer_comparison"]
)
team_highlights = team_analytics["highlights"]


# ==================================================
# DEVELOPER RISK DETECTION
# ==================================================

def calculate_risk_results():

    if not developers:
        return {}

    average_flow = sum(
        flow_results[d]["flow_score"] for d in developers
    ) / len(developers)

    average_tax = sum(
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

    results = {}

    for developer in developers:

        flow_score = flow_results[developer]["flow_score"]
        context_tax = context_results[developer][
            "estimated_context_switching_tax"
        ]
        interruptions = context_results[developer][
            "interruption_events"
        ]
        switches = context_results[developer]["context_switches"]

        factors = []
        recommendations = []

        if flow_score < average_flow:
            factors.append("Flow score is below the team average.")
            recommendations.append(
                "Review coding-session patterns and protect focused work."
            )

        if context_tax > average_tax:
            factors.append(
                "Estimated context-switching tax is above the team average."
            )
            recommendations.append(
                "Review interruption frequency and avoid unnecessary switching."
            )

        if interruptions > average_interruptions:
            factors.append(
                "Interruption events are above the team average."
            )
            recommendations.append(
                "Consider grouping notifications and reducing unnecessary interruptions."
            )

        if switches > average_switches:
            factors.append(
                "Application switches are above the team average."
            )
            recommendations.append(
                "Group similar activities to reduce frequent application changes."
            )

        score = len(factors)

        level = (
            "High" if score >= 3
            else "Medium" if score == 2
            else "Low"
        )

        results[developer] = {
            "risk_score": score,
            "risk_level": level,
            "flow_score": flow_score,
            "context_switching_tax": context_tax,
            "interruption_events": interruptions,
            "context_switches": switches,
            "risk_factors": factors,
            "recommendations": recommendations
        }

    return results


risk_results = calculate_risk_results()


# ==================================================
# CHART THEME
# ==================================================

def apply_chart_theme(fig):
    fig.update_layout(
        paper_bgcolor="#101827",
        plot_bgcolor="#1E293B",
        font=dict(color="#FFFFFF", size=12),
        title_font_color="#FFFFFF",
        legend_font_color="#FFFFFF",
        xaxis=dict(
            title_font_color="#FFFFFF",
            tickfont_color="#FFFFFF",
            gridcolor="#334155"
        ),
        yaxis=dict(
            title_font_color="#FFFFFF",
            tickfont_color="#FFFFFF",
            gridcolor="#334155"
        )
    )
    return fig


def show_bar(data, x, y, title, color=None):
    fig = px.bar(
        data, x=x, y=y, title=title,
        color=color if color else x
    )
    st.plotly_chart(
        apply_chart_theme(fig),
        use_container_width=True
    )


# ==================================================
# SIDEBAR NAVIGATION
# ==================================================

st.sidebar.title("🧠 CogniStream")
st.sidebar.caption(
    "Developer Flow-State & Cognitive Load Analytics"
)
st.sidebar.markdown("---")

page = st.sidebar.radio(
    "Navigation",
    [
        "Overview",
        "Focus Analytics",
        "Interruption Analysis",
        "Context-Switching Tax",
        "Flow-State Analytics",
        "Productivity Insights",
        "Developer Risk Detection",
        "Date-wise Analytics",
        "Cognitive Load Analytics",
        "AI Recommendations",
        "What-If Simulation",
        "Team Insights",
        "Advanced Team Analytics"
    ]
)

st.sidebar.markdown("---")
st.sidebar.caption("CogniStream | Prototype Version 1.0")

selected_developer = st.sidebar.selectbox(
    "Select Developer", developers
)


# ==================================================
# COMMON DEVELOPER METRICS
# ==================================================

developer_data = df[
    df["developer"] == selected_developer
].copy()

total_time = developer_data["duration_minutes"].sum()

coding_data = developer_data[
    developer_data["event_type"] == "coding"
]

coding_time = coding_data["duration_minutes"].sum()

slack_count = len(
    developer_data[developer_data["application"] == "Slack"]
)

context_switches = context_results[selected_developer][
    "context_switches"
]

focus_score = (
    coding_time / total_time * 100 if total_time > 0 else 0
)


# ==================================================
# 1. OVERVIEW
# ==================================================

if page == "Overview":

    st.title("🧠 Developer Productivity Overview")
    st.write(
        "Monitor developer activity, focus patterns and productivity indicators."
    )

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Activity Time", f"{total_time:.0f} min")
    c2.metric("Coding Time", f"{coding_time:.0f} min")
    c3.metric("Focus Score", f"{focus_score:.2f}%")
    c4.metric("Context Switches", context_switches)

    st.markdown("---")
    st.subheader("Application Usage")

    app_usage = (
        developer_data.groupby("application")["duration_minutes"]
        .sum().reset_index()
    )

    show_bar(
        app_usage, "application", "duration_minutes",
        "Time Spent Across Applications"
    )

    st.subheader("Activity Distribution")

    event_usage = (
        developer_data.groupby("event_type")["duration_minutes"]
        .sum().reset_index()
    )

    fig = px.pie(
        event_usage, names="event_type",
        values="duration_minutes",
        title="Developer Activity Distribution"
    )
    fig.update_layout(
        paper_bgcolor="#101827", font_color="#FFFFFF"
    )
    st.plotly_chart(fig, use_container_width=True)


# ==================================================
# 2. FOCUS ANALYTICS
# ==================================================

elif page == "Focus Analytics":

    st.title("🎯 Focus Analytics")
    st.write("Analyze coding activity and estimated focus patterns.")

    c1, c2, c3 = st.columns(3)
    c1.metric("Coding Time", f"{coding_time:.0f} min")
    c2.metric("Total Activity", f"{total_time:.0f} min")
    c3.metric("Focus Score", f"{focus_score:.2f}%")

    st.markdown("---")
    st.subheader("Activity Timeline")

    timeline = developer_data.sort_values("timestamp")

    fig = px.scatter(
        timeline,
        x="timestamp",
        y="application",
        size="duration_minutes",
        color="event_type",
        title="Developer Activity Timeline",
        hover_data=["duration_minutes"]
    )
    st.plotly_chart(
        apply_chart_theme(fig), use_container_width=True
    )

    st.subheader("Activity Records")
    st.dataframe(timeline, use_container_width=True)


# ==================================================
# 3. INTERRUPTION ANALYSIS
# ==================================================

elif page == "Interruption Analysis":

    st.title("🔔 Interruption Analysis")
    st.write("Understand interruptions and application usage patterns.")

    interruption_data = developer_data[
        developer_data["event_type"] == "interruption"
    ]

    c1, c2, c3 = st.columns(3)
    c1.metric("Interruption Events", len(interruption_data))
    c2.metric(
        "Interruption Duration",
        f"{interruption_data['duration_minutes'].sum():.0f} min"
    )
    c3.metric("Application Switches", context_switches)

    st.markdown("---")
    st.subheader("Application Activity")

    app_counts = (
        developer_data.groupby("application")
        .size().reset_index(name="event_count")
    )

    show_bar(
        app_counts, "application", "event_count",
        "Application Usage Frequency"
    )

    st.subheader("Interruption Records")
    st.dataframe(interruption_data, use_container_width=True)


# ==================================================
# 4. CONTEXT-SWITCHING TAX
# ==================================================

elif page == "Context-Switching Tax":

    st.title("🔄 Context-Switching Tax Analysis")
    st.write(
        "Estimate the time associated with interruptions and switching "
        "between applications."
    )

    result = context_results[selected_developer]

    c1, c2, c3 = st.columns(3)
    c1.metric("Context Switches", result["context_switches"])
    c2.metric("Interruption Events", result["interruption_events"])
    c3.metric(
        "Estimated Context Tax",
        f"{result['estimated_context_switching_tax']} min"
    )

    c4, c5 = st.columns(2)
    c4.metric(
        "Interruption Duration",
        f"{result['interruption_duration']} min"
    )
    c5.metric(
        "Estimated Recovery Loss",
        f"{result['estimated_recovery_loss']} min"
    )

    st.markdown("---")
    st.subheader("Context-Switching Tax Breakdown")

    breakdown = pd.DataFrame({
        "Category": [
            "Interruption Duration",
            "Estimated Recovery Loss"
        ],
        "Minutes": [
            result["interruption_duration"],
            result["estimated_recovery_loss"]
        ]
    })

    show_bar(
        breakdown, "Category", "Minutes",
        "Estimated Time Breakdown"
    )

    st.subheader("Team Comparison")

    comparison = pd.DataFrame([
        {
            "Developer": d,
            "Estimated Context Tax": context_results[d][
                "estimated_context_switching_tax"
            ]
        }
        for d in developers
    ])

    show_bar(
        comparison, "Developer", "Estimated Context Tax",
        "Context-Switching Tax Across Developers"
    )

    st.caption(
        "Recovery loss is an estimate based on a fixed assumption, "
        "not directly measured recovery time."
    )


# ==================================================
# 5. FLOW-STATE ANALYTICS
# ==================================================

elif page == "Flow-State Analytics":

    st.title("🌊 Flow-State Analytics")
    st.write(
        "Analyze longer coding sessions and estimate potential flow periods."
    )

    result = flow_results[selected_developer]

    c1, c2, c3 = st.columns(3)
    c1.metric("Flow Score", f"{result['flow_score']:.2f}%")
    c2.metric(
        "Estimated Flow Time",
        f"{result['estimated_flow_time']} min"
    )
    c3.metric("Flow Sessions", result["flow_sessions"])

    c4, c5, c6 = st.columns(3)
    c4.metric(
        "Total Coding Time",
        f"{result['total_coding_time']} min"
    )
    c5.metric("Coding Sessions", result["total_coding_sessions"])
    c6.metric(
        "Longest Coding Session",
        f"{result['longest_coding_session']} min"
    )

    st.markdown("---")
    st.subheader("Estimated Flow Time Distribution")

    other_time = max(
        0,
        result["total_coding_time"] - result["estimated_flow_time"]
    )

    flow_breakdown = pd.DataFrame({
        "Category": ["Estimated Flow Time", "Other Coding Time"],
        "Minutes": [result["estimated_flow_time"], other_time]
    })

    fig = px.pie(
        flow_breakdown, names="Category", values="Minutes",
        title="Coding Time Distribution"
    )
    fig.update_layout(
        paper_bgcolor="#101827", font_color="#FFFFFF"
    )
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Team Flow Score Comparison")

    flow_comparison = pd.DataFrame([
        {
            "Developer": d,
            "Flow Score": flow_results[d]["flow_score"]
        }
        for d in developers
    ])

    show_bar(
        flow_comparison, "Developer", "Flow Score",
        "Estimated Flow Score by Developer"
    )

    st.caption(
        "Flow score is an activity-based estimate, not a direct "
        "measurement of a developer's mental state."
    )


# ==================================================
# 6. PRODUCTIVITY INSIGHTS
# ==================================================

elif page == "Productivity Insights":

    st.title("💡 Developer Productivity Insights")
    st.write(
        "Rule-based insights generated from developer activity analytics."
    )

    total_insights = len(productivity_insights)
    improvement_count = sum(
        1 for item in productivity_insights if item["recommendation"]
    )
    categories = len(set(
        item["category"] for item in productivity_insights
    ))

    c1, c2, c3 = st.columns(3)
    c1.metric("Total Insights", total_insights)
    c2.metric("Improvement Opportunities", improvement_count)
    c3.metric("Insight Categories", categories)

    st.markdown("---")
    st.subheader(f"Insights for {selected_developer}")

    selected_insights = [
        item for item in productivity_insights
        if item["developer"] == selected_developer
    ]

    if selected_insights:
        for item in selected_insights:
            with st.expander(item["title"]):
                st.write(f"**Category:** {item['category']}")
                st.write(item["description"])
                st.write("**Recommendation:**")
                st.info(item["recommendation"])
    else:
        st.info("No individual insights available for this developer.")

    st.markdown("---")
    st.subheader("Complete Team Insights")

    for item in productivity_insights:
        with st.expander(f"{item['developer']} — {item['title']}"):
            st.write(f"**Category:** {item['category']}")
            st.write(item["description"])
            st.write("**Recommendation:**")
            st.info(item["recommendation"])


# ==================================================
# 7. DEVELOPER RISK DETECTION
# ==================================================

elif page == "Developer Risk Detection":

    st.title("⚠️ Developer Risk Detection")
    st.write(
        "Identify developers who may need attention based on estimated "
        "flow scores, interruptions and application switching."
    )

    result = risk_results[selected_developer]
    level = result["risk_level"]

    if level == "High":
        st.error(f"High Risk — {selected_developer}")
    elif level == "Medium":
        st.warning(f"Medium Risk — {selected_developer}")
    else:
        st.success(f"Low Risk — {selected_developer}")

    c1, c2, c3 = st.columns(3)
    c1.metric("Risk Score", f"{result['risk_score']} / 4")
    c2.metric("Risk Level", level)
    c3.metric("Flow Score", f"{result['flow_score']:.2f}%")

    c4, c5, c6 = st.columns(3)
    c4.metric(
        "Estimated Context Tax",
        f"{result['context_switching_tax']} min"
    )
    c5.metric("Interruption Events", result["interruption_events"])
    c6.metric("Application Switches", result["context_switches"])

    st.markdown("---")
    st.subheader("Risk Factors")

    if result["risk_factors"]:
        for factor in result["risk_factors"]:
            st.warning(factor)
    else:
        st.success("No risk factors identified by the current rules.")

    st.subheader("Recommended Improvements")

    if result["recommendations"]:
        for recommendation in result["recommendations"]:
            st.info(recommendation)
    else:
        st.success("No specific recommendations at this time.")

    st.markdown("---")
    st.subheader("Team Risk Comparison")

    risk_comparison = pd.DataFrame([
        {
            "Developer": d,
            "Risk Score": risk_results[d]["risk_score"],
            "Risk Level": risk_results[d]["risk_level"],
            "Flow Score": risk_results[d]["flow_score"],
            "Context Tax": risk_results[d]["context_switching_tax"]
        }
        for d in developers
    ])

    fig = px.bar(
        risk_comparison,
        x="Developer",
        y="Risk Score",
        color="Risk Level",
        title="Developer Risk Score Comparison",
        hover_data=["Flow Score", "Context Tax"],
        category_orders={"Risk Level": ["Low", "Medium", "High"]}
    )
    st.plotly_chart(
        apply_chart_theme(fig), use_container_width=True
    )

    st.subheader("Detailed Risk Report")
    st.dataframe(
        risk_comparison, use_container_width=True, hide_index=True
    )

    st.caption(
        "Risk levels are prototype indicators based on relative team averages. "
        "They do not diagnose burnout, mental-health conditions or actual "
        "employee performance."
    )


# ==================================================
# 8. DATE-WISE ANALYTICS
# ==================================================

elif page == "Date-wise Analytics":

    st.title("📅 Date-wise Developer Analytics")
    st.write(
        "Track daily developer activity, coding time, interruptions, "
        "application switches and estimated focus scores."
    )

    if daily_df.empty:
        st.warning("No date-wise activity data is available.")
    else:
        selected_daily = daily_df[
            daily_df["developer"] == selected_developer
        ].copy()

        if selected_daily.empty:
            st.info("No daily records found for this developer.")
        else:
            available_dates = sorted(
                selected_daily["date"].unique(), reverse=True
            )

            selected_date = st.selectbox(
                "Select Date",
                available_dates,
                format_func=lambda x: x.strftime("%d %B %Y")
            )

            date_result = selected_daily[
                selected_daily["date"] == selected_date
            ].iloc[0]

            st.markdown("---")
            st.subheader(
                f"Daily Report — {selected_date.strftime('%d %B %Y')}"
            )

            c1, c2, c3 = st.columns(3)
            c1.metric(
                "Total Activity Time",
                f"{date_result['total_activity_time']:.0f} min"
            )
            c2.metric(
                "Coding Time",
                f"{date_result['coding_time']:.0f} min"
            )
            c3.metric(
                "Focus Score",
                f"{date_result['focus_score']:.2f}%"
            )

            c4, c5, c6 = st.columns(3)
            c4.metric(
                "Interruptions", int(date_result["interruption_count"])
            )
            c5.metric(
                "Application Switches",
                int(date_result["application_switches"])
            )
            c6.metric("Total Events", int(date_result["total_events"]))

            st.markdown("---")
            st.subheader("Daily Focus Score Trend")

            fig = px.line(
                selected_daily.sort_values("date"),
                x="date", y="focus_score",
                markers=True,
                title=f"Focus Score Trend — {selected_developer}"
            )
            fig.update_yaxes(title="Focus Score (%)", range=[0, 100])
            st.plotly_chart(
                apply_chart_theme(fig), use_container_width=True
            )

            st.subheader("Daily Coding Time")
            show_bar(
                selected_daily.sort_values("date"),
                "date", "coding_time",
                f"Daily Coding Time — {selected_developer}"
            )

            st.subheader("Daily Interruption Count")
            show_bar(
                selected_daily.sort_values("date"),
                "date", "interruption_count",
                f"Daily Interruptions — {selected_developer}"
            )

            st.markdown("---")
            st.subheader("Daily Activity History")

            display_data = selected_daily.sort_values(
                "date", ascending=False
            ).copy()
            display_data["date"] = display_data["date"].dt.strftime(
                "%d-%m-%Y"
            )
            st.dataframe(
                display_data, use_container_width=True, hide_index=True
            )

            st.caption(
                "Daily focus score is coding time divided by total recorded "
                "activity time. It is an activity-based indicator."
            )

            st.markdown("---")
            st.subheader("Team Comparison for Selected Date")

            team_daily = daily_df[
                daily_df["date"] == selected_date
            ].copy()

            if not team_daily.empty:
                fig = px.bar(
                    team_daily,
                    x="developer",
                    y="focus_score",
                    color="developer",
                    title="Developer Focus Score Comparison"
                )
                fig.update_yaxes(range=[0, 100])
                st.plotly_chart(
                    apply_chart_theme(fig), use_container_width=True
                )
                st.dataframe(
                    team_daily, use_container_width=True, hide_index=True
                )


# ==================================================
# 9. COGNITIVE LOAD ANALYTICS
# ==================================================

elif page == "Cognitive Load Analytics":

    st.title("🧠 Cognitive Load Analytics")
    st.write(
        "Estimate workload patterns using interruptions, application "
        "switching and activity distribution."
    )

    if cognitive_df.empty:
        st.warning("No cognitive-load data is available.")
    else:
        selected_load = cognitive_df[
            cognitive_df["developer"] == selected_developer
        ].copy()

        if selected_load.empty:
            st.info("No cognitive-load records found for this developer.")
        else:
            load_dates = sorted(
                selected_load["date"].unique(), reverse=True
            )

            load_date = st.selectbox(
                "Select Analysis Date",
                load_dates,
                key="cognitive_load_date"
            )

            load_result = selected_load[
                selected_load["date"] == load_date
            ].iloc[0]

            st.markdown("---")
            st.subheader(f"Load Report — {load_date}")

            c1, c2, c3 = st.columns(3)
            c1.metric(
                "Cognitive Load Score",
                f"{load_result['cognitive_load_score']:.2f} / 100"
            )
            c2.metric(
                "Load Classification",
                load_result["cognitive_load_level"]
            )
            c3.metric(
                "Interruption Rate",
                f"{load_result['interruption_rate']:.2f} / hour"
            )

            c4, c5, c6 = st.columns(3)
            c4.metric(
                "Application Switch Rate",
                f"{load_result['switch_rate']:.2f} / hour"
            )
            c5.metric(
                "Task Review Count",
                int(load_result["task_review_count"])
            )
            c6.metric(
                "Coding Time",
                f"{load_result['coding_time']:.0f} min"
            )

            st.markdown("---")
            st.subheader("Cognitive Load Classification")

            score = load_result["cognitive_load_score"]

            if score >= 65:
                st.error(
                    "High estimated cognitive load. Review interruption "
                    "and application-switching patterns."
                )
            elif score >= 35:
                st.warning(
                    "Moderate estimated cognitive load. Review activity distribution."
                )
            else:
                st.success(
                    "Low estimated cognitive load based on recorded indicators."
                )

            st.markdown("---")
            st.subheader("Daily Cognitive Load Trend")

            fig = px.line(
                selected_load.sort_values("date"),
                x="date",
                y="cognitive_load_score",
                markers=True,
                title=f"Cognitive Load Trend — {selected_developer}"
            )
            fig.update_yaxes(range=[0, 100])
            st.plotly_chart(
                apply_chart_theme(fig), use_container_width=True
            )

            st.subheader("Cognitive Load Classification by Date")

            fig = px.bar(
                selected_load.sort_values("date"),
                x="date",
                y="cognitive_load_score",
                color="cognitive_load_level",
                title="Daily Cognitive Load Classification"
            )
            fig.update_layout(yaxis_range=[0, 100])
            st.plotly_chart(
                apply_chart_theme(fig), use_container_width=True
            )

            st.markdown("---")
            st.subheader("Team Cognitive Load Comparison")

            team_load = cognitive_df[
                cognitive_df["date"] == load_date
            ].copy()

            if not team_load.empty:
                fig = px.bar(
                    team_load,
                    x="developer",
                    y="cognitive_load_score",
                    color="cognitive_load_level",
                    title="Estimated Cognitive Load Across Developers"
                )
                fig.update_layout(yaxis_range=[0, 100])
                st.plotly_chart(
                    apply_chart_theme(fig), use_container_width=True
                )
                st.dataframe(
                    team_load, use_container_width=True, hide_index=True
                )

            st.markdown("---")
            st.subheader("Detailed Cognitive Load Report")
            st.dataframe(
                selected_load, use_container_width=True, hide_index=True
            )

            st.caption(
                "Cognitive-load scores are heuristic estimates based on "
                "activity data and relative normalization. They do not "
                "directly measure mental workload, stress or wellbeing. "
                "A zero score may indicate insufficient recorded activity."
            )


# ==================================================
# 10. AI RECOMMENDATIONS
# ==================================================

elif page == "AI Recommendations":

    st.title("🤖 AI-Powered Developer Recommendations")
    st.write(
        "Productivity suggestions generated from focus, interruptions, "
        "context switching and estimated cognitive-load indicators."
    )

    if not ai_recommendations:
        st.warning("No recommendations are available.")
    else:
        selected_recommendations = next(
            (
                item["recommendations"]
                for item in ai_recommendations
                if item["developer"] == selected_developer
            ),
            []
        )

        all_recommendations = [
            rec
            for report in ai_recommendations
            for rec in report["recommendations"]
        ]

        total_recommendations = len(all_recommendations)
        high_priority = sum(
            1 for item in all_recommendations
            if item["priority"] == "High"
        )
        medium_priority = sum(
            1 for item in all_recommendations
            if item["priority"] == "Medium"
        )
        low_priority = sum(
            1 for item in all_recommendations
            if item["priority"] == "Low"
        )

        st.markdown("---")
        st.subheader("Recommendation Overview")

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Total Recommendations", total_recommendations)
        c2.metric("High Priority", high_priority)
        c3.metric("Medium Priority", medium_priority)
        c4.metric("Low Priority", low_priority)

        st.markdown("---")
        st.subheader(f"Recommendations for {selected_developer}")

        if selected_recommendations:
            for index, item in enumerate(
                selected_recommendations, start=1
            ):
                with st.expander(
                    f"{index}. {item['category']} — {item['priority']} Priority",
                    expanded=True
                ):
                    if item["priority"] == "High":
                        st.error(f"Priority: {item['priority']}")
                    elif item["priority"] == "Medium":
                        st.warning(f"Priority: {item['priority']}")
                    else:
                        st.success(f"Priority: {item['priority']}")

                    st.write("**Observation**")
                    st.write(item["observation"])
                    st.write("**Recommended Action**")
                    st.info(item["recommendation"])
        else:
            st.info("No recommendations available for this developer.")

        st.markdown("---")
        st.subheader("Team Recommendation Summary")

        team_summary_rows = []

        for report in ai_recommendations:
            items = report["recommendations"]
            team_summary_rows.append({
                "Developer": report["developer"],
                "Total Recommendations": len(items),
                "High Priority": sum(
                    1 for item in items if item["priority"] == "High"
                ),
                "Medium Priority": sum(
                    1 for item in items if item["priority"] == "Medium"
                ),
                "Low Priority": sum(
                    1 for item in items if item["priority"] == "Low"
                )
            })

        st.dataframe(
            pd.DataFrame(team_summary_rows),
            use_container_width=True,
            hide_index=True
        )

        st.subheader("Priority Distribution Across the Team")

        priority_data = pd.DataFrame({
            "Priority": ["High", "Medium", "Low"],
            "Count": [high_priority, medium_priority, low_priority]
        })

        show_bar(
            priority_data, "Priority", "Count",
            "Team Recommendation Priority Distribution"
        )

        st.markdown("---")
        st.subheader("Complete Team Recommendations")

        for report in ai_recommendations:
            with st.expander(
                f"{report['developer']} — "
                f"{len(report['recommendations'])} Recommendations"
            ):
                for item in report["recommendations"]:
                    st.write(f"**{item['category']}**")
                    st.write(f"Priority: {item['priority']}")
                    st.write(f"Observation: {item['observation']}")
                    st.write(f"Recommendation: {item['recommendation']}")
                    st.markdown("---")

        st.caption(
            "Recommendations are rule-based decision-support suggestions, "
            "not scientifically validated AI predictions or direct "
            "measurements of developer wellbeing."
        )


# ==================================================
# 11. WHAT-IF SIMULATION
# ==================================================

elif page == "What-If Simulation":

    st.title("🔮 What-If Simulation")
    st.write(
        "Explore how reducing interruptions and application switching "
        "could influence developer focus indicators."
    )

    st.markdown("---")
    st.subheader("Simulation Controls")

    c1, c2 = st.columns(2)

    with c1:
        slack_reduction = st.slider(
            "Reduce Slack interruptions (%)",
            0, 100, 30, 5
        )

    with c2:
        switch_reduction = st.slider(
            "Reduce application switches (%)",
            0, 100, 20, 5
        )

    sorted_data = developer_data.sort_values("timestamp").copy()

    baseline_total = sorted_data["duration_minutes"].sum()

    baseline_coding = sorted_data[
        (sorted_data["event_type"] == "coding") &
        (sorted_data["application"] == "VS Code")
    ]["duration_minutes"].sum()

    baseline_slack = sorted_data[
        sorted_data["application"] == "Slack"
    ]

    baseline_slack_events = len(baseline_slack)
    baseline_slack_duration = baseline_slack[
        "duration_minutes"
    ].sum()

    applications = sorted_data["application"].tolist()

    baseline_switches = sum(
        1 for previous, current in zip(
            applications, applications[1:]
        )
        if previous != current
    )

    baseline_focus = (
        baseline_coding / baseline_total * 100
        if baseline_total > 0 else 0
    )

    recovered_slack_time = (
        baseline_slack_duration * slack_reduction / 100
    )

    reduced_slack_events = round(
        baseline_slack_events * slack_reduction / 100
    )

    remaining_slack_events = max(
        0, baseline_slack_events - reduced_slack_events
    )

    potential_focus_time = baseline_coding + recovered_slack_time

    potential_focus_score = (
        min(potential_focus_time / baseline_total * 100, 100)
        if baseline_total > 0 else 0
    )

    avoided_switches = round(
        baseline_switches * switch_reduction / 100
    )

    remaining_switches = max(
        0, baseline_switches - avoided_switches
    )

    recovery_saved = avoided_switches * 5

    st.markdown("---")
    st.subheader(f"Simulation Results — {selected_developer}")

    c1, c2, c3 = st.columns(3)
    c1.metric("Current Focus Score", f"{baseline_focus:.2f}%")
    c2.metric(
        "Potential Focus Opportunity",
        f"{potential_focus_score:.2f}%",
        delta=(
            f"{potential_focus_score - baseline_focus:.2f} "
            "percentage points"
        )
    )
    c3.metric(
        "Potential Focus Time", f"{potential_focus_time:.1f} min"
    )

    c4, c5, c6 = st.columns(3)
    c4.metric("Slack Events Reduced", reduced_slack_events)
    c5.metric(
        "Potential Slack Time Recovered",
        f"{recovered_slack_time:.1f} min"
    )
    c6.metric("Application Switches Avoided", avoided_switches)

    st.metric(
        "Estimated Recovery Time Saved",
        f"{recovery_saved} min"
    )

    st.markdown("---")
    st.subheader("Before vs Simulated Focus Opportunity")

    focus_comparison = pd.DataFrame({
        "Scenario": ["Current Activity", "Simulated Scenario"],
        "Focus Score": [baseline_focus, potential_focus_score]
    })

    fig = px.bar(
        focus_comparison,
        x="Scenario", y="Focus Score",
        color="Scenario",
        title="Current vs Potential Focus Score"
    )
    fig.update_yaxes(range=[0, 100])
    st.plotly_chart(
        apply_chart_theme(fig), use_container_width=True
    )

    st.subheader("Interruption Reduction Impact")

    interruption_comparison = pd.DataFrame({
        "Scenario": ["Current", "Simulated"],
        "Slack Events": [
            baseline_slack_events, remaining_slack_events
        ]
    })

    show_bar(
        interruption_comparison,
        "Scenario", "Slack Events",
        "Slack Interruption Comparison"
    )

    st.subheader("Application Switching Impact")

    switch_comparison = pd.DataFrame({
        "Scenario": ["Current", "Simulated"],
        "Application Switches": [
            baseline_switches, remaining_switches
        ]
    })

    show_bar(
        switch_comparison,
        "Scenario", "Application Switches",
        "Application Switch Comparison"
    )

    st.markdown("---")
    st.subheader("Simulation Interpretation")

    st.write(
        f"Reducing Slack interruptions by {slack_reduction}% could make "
        f"approximately {recovered_slack_time:.1f} minutes available "
        "for other work, based on recorded Slack duration."
    )

    st.write(
        f"Reducing application switches by {switch_reduction}% "
        f"could avoid approximately {avoided_switches} switches."
    )

    st.info(
        "These are hypothetical estimates, not measured productivity "
        "improvements. Recovered Slack time is treated as potential focus "
        "time, and five minutes per avoided application switch is an "
        "assumption. This simulation does not directly predict flow state "
        "or cognitive load."
    )


# ==================================================
# 12. TEAM INSIGHTS
# ==================================================

elif page == "Team Insights":

    st.title("👥 Team Productivity Insights")
    st.write(
        "Compare focus, flow, context-switching and risk indicators "
        "across the development team."
    )

    team_rows = []

    for developer in developers:

        dev_data = df[df["developer"] == developer]

        dev_total = dev_data["duration_minutes"].sum()

        dev_coding = dev_data[
            dev_data["event_type"] == "coding"
        ]["duration_minutes"].sum()

        dev_focus = (
            dev_coding / dev_total * 100 if dev_total > 0 else 0
        )

        team_rows.append({
            "Developer": developer,
            "Focus Score": round(dev_focus, 2),
            "Flow Score": round(
                flow_results[developer]["flow_score"], 2
            ),
            "Estimated Flow Time": flow_results[developer][
                "estimated_flow_time"
            ],
            "Context Switches": context_results[developer][
                "context_switches"
            ],
            "Estimated Context Tax": context_results[developer][
                "estimated_context_switching_tax"
            ],
            "Risk Level": risk_results[developer]["risk_level"]
        })

    team_df = pd.DataFrame(team_rows)

    c1, c2, c3 = st.columns(3)
    c1.metric(
        "Average Focus Score",
        f"{team_df['Focus Score'].mean():.2f}%"
    )
    c2.metric(
        "Average Flow Score",
        f"{team_df['Flow Score'].mean():.2f}%"
    )
    c3.metric(
        "Average Context Tax",
        f"{team_df['Estimated Context Tax'].mean():.0f} min"
    )

    st.markdown("---")
    st.subheader("Team Performance Table")
    st.dataframe(team_df, use_container_width=True, hide_index=True)

    st.subheader("Focus Score Comparison")
    show_bar(
        team_df, "Developer", "Focus Score",
        "Focus Score Across Developers"
    )

    st.subheader("Flow Score Comparison")
    show_bar(
        team_df, "Developer", "Flow Score",
        "Flow Score Across Developers"
    )

    st.subheader("Developer Risk Overview")
    show_bar(
        team_df, "Developer", "Estimated Context Tax",
        "Risk and Context-Switching Comparison",
        color="Risk Level"
    )


# ==================================================
# 13. ADVANCED TEAM ANALYTICS
# ==================================================

elif page == "Advanced Team Analytics":

    st.title("📊 Advanced Team-Level Analytics")

    st.write(
        "Analyze overall team activity, compare developer indicators "
        "and identify team-wide productivity patterns."
    )

    if not team_summary or team_comparison.empty:

        st.warning("No team analytics data is available.")

    else:

        st.markdown("---")
        st.subheader("Team Overview")

        c1, c2, c3, c4 = st.columns(4)

        c1.metric(
            "Total Developers",
            team_summary["total_developers"]
        )

        c2.metric(
            "Total Activity Time",
            f"{team_summary['total_activity_time']:.0f} min"
        )

        c3.metric(
            "Total Coding Time",
            f"{team_summary['total_coding_time']:.0f} min"
        )

        c4.metric(
            "Team Focus Score",
            f"{team_summary['team_focus_score']:.2f}%"
        )

        c5, c6, c7, c8 = st.columns(4)

        c5.metric(
            "Average Focus Score",
            f"{team_summary['average_focus_score']:.2f}%"
        )

        c6.metric(
            "Average Flow Score",
            f"{team_summary['average_flow_score']:.2f}%"
        )

        c7.metric(
            "Total Interruptions",
            team_summary["total_interruption_events"]
        )

        c8.metric(
            "Total Application Switches",
            team_summary["total_application_switches"]
        )

        c9, c10, c11 = st.columns(3)

        c9.metric(
            "Total Slack Events",
            team_summary["total_slack_events"]
        )

        c10.metric(
            "Average Interruptions",
            team_summary["average_interruption_events"]
        )

        c11.metric(
            "Average Context Tax",
            f"{team_summary['average_context_switching_tax']:.0f} min"
        )

        st.markdown("---")
        st.subheader("Developer Comparison")

        comparison_display = team_comparison.rename(columns={
            "developer": "Developer",
            "total_activity_time": "Total Activity Time",
            "coding_time": "Coding Time",
            "focus_score": "Focus Score",
            "flow_score": "Flow Score",
            "estimated_flow_time": "Estimated Flow Time",
            "slack_events": "Slack Events",
            "interruption_events": "Interruption Events",
            "application_switches": "Application Switches",
            "estimated_context_switching_tax": "Estimated Context Tax"
        })

        st.dataframe(
            comparison_display,
            use_container_width=True,
            hide_index=True
        )

        st.markdown("---")
        st.subheader("Team Focus Score Comparison")

        show_bar(
            comparison_display,
            "Developer",
            "Focus Score",
            "Focus Score Across Developers"
        )

        st.subheader("Team Flow Score Comparison")

        show_bar(
            comparison_display,
            "Developer",
            "Flow Score",
            "Estimated Flow Score Across Developers"
        )

        st.subheader("Coding Time Comparison")

        show_bar(
            comparison_display,
            "Developer",
            "Coding Time",
            "Coding Time Across Developers"
        )

        st.subheader("Interruption Comparison")

        show_bar(
            comparison_display,
            "Developer",
            "Interruption Events",
            "Interruption Events Across Developers"
        )

        st.subheader("Application Switching Comparison")

        show_bar(
            comparison_display,
            "Developer",
            "Application Switches",
            "Application Switches Across Developers"
        )

        st.subheader("Estimated Context-Switching Tax")

        show_bar(
            comparison_display,
            "Developer",
            "Estimated Context Tax",
            "Estimated Context-Switching Tax Across Developers"
        )

        st.markdown("---")
        st.subheader("Team Highlights")

        c1, c2 = st.columns(2)

        with c1:
            st.info(
                f"**Highest Focus Score**\n\n"
                f"{team_highlights['highest_focus_developer']} — "
                f"{team_highlights['highest_focus_score']:.2f}%"
            )

            st.info(
                f"**Highest Flow Score**\n\n"
                f"{team_highlights['highest_flow_developer']} — "
                f"{team_highlights['highest_flow_score']:.2f}%"
            )

            st.warning(
                f"**Most Interruptions**\n\n"
                f"{team_highlights['most_interruptions_developer']} — "
                f"{team_highlights['most_interruptions']}"
            )

        with c2:
            st.warning(
                f"**Highest Estimated Context Tax**\n\n"
                f"{team_highlights['highest_context_tax_developer']} — "
                f"{team_highlights['highest_context_tax']} minutes"
            )

            st.info(
                f"**Most Application Switches**\n\n"
                f"{team_highlights['most_switches_developer']} — "
                f"{team_highlights['most_switches']}"
            )

        st.markdown("---")

        st.caption(
            "Team metrics are based on recorded activity indicators. "
            "Focus and flow scores are estimates, and context-switching "
            "recovery time uses an assumption. These results should not "
            "be treated as definitive rankings of developer performance "
            "or wellbeing."
        )


# ==================================================
# FOOTER
# ==================================================

st.markdown("---")

st.caption(
    "CogniStream | Developer Flow-State & Cognitive Load Analytics | "
    "Internship Project Prototype"
)
