
import pandas as pd
import streamlit as st


def _as_text(value):

    if value is None or value == [] or value == {}:
        return "Not provided"

    if isinstance(value, (list, tuple, set)):
        return ", ".join(str(x) for x in value) if value else "Not provided"

    if isinstance(value, dict):
        return "; ".join(f"{k}: {v}" for k, v in value.items())

    return str(value)


def _experience_text(value):

    if value is None or value == []:
        return "Not provided"

    if isinstance(value, list):

        parts = []

        for item in value:

            if isinstance(item, dict):
                experience = item.get("experience", item)
                evidence = item.get("evidence_skills", [])

                text = str(experience)

                if evidence:
                    text += " (Evidence: " + ", ".join(evidence) + ")"

                parts.append(text)

            else:
                parts.append(str(item))

        return "\n\n".join("• " + x for x in parts)

    return str(value)


def render_inputs():
    """Render input controls and return their values."""

    st.markdown("""
    <style>
    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }

    div[data-testid="stMetric"] {
        background: #202A3A;
        border: 1px solid #34445C;
        padding: 14px;
        border-radius: 12px;
    }

    div[data-testid="stMetricLabel"] {
        color: #B8C7DC;
    }

    div[data-testid="stMetricValue"] {
        color: #FFFFFF;
    }

    </style>
    """, unsafe_allow_html=True)

    st.title("📄 AI Resume Screening System")

    st.caption(
        "Intelligent candidate matching, ranking and evaluation"
    )

    with st.sidebar:

        st.header("💼 Job Description")

        job_description = st.text_area(
            "Paste the job description",
            height=250,
            key="ui_job_description",
            placeholder=(
                "Example: Python Developer. "
                "Required: Python, SQL. "
                "Preferred: Docker, Machine Learning."
            )
        )

        st.divider()

        st.subheader("⚙️ Update Requirements")

        extra_text = st.text_area(
            "Additional required skills",
            height=100,
            key="ui_extra_requirements",
            placeholder="Example: AWS, Docker, PostgreSQL",
            help="Separate skills with commas or new lines."
        )

    extra_requirements = [
        item.strip()
        for line in extra_text.splitlines()
        for item in line.split(",")
        if item.strip()
    ]

    col1, col2 = st.columns([1.3, 1])

    with col1:

        st.subheader("📂 Upload Resumes")

        uploaded_files = st.file_uploader(
            "Choose PDF or DOCX resumes",
            type=["pdf", "docx"],
            accept_multiple_files=True,
            key="ui_resume_uploads"
        )

        uploaded_files = uploaded_files or []

        if uploaded_files:

            st.success(
                f"{len(uploaded_files)} resume(s) selected"
            )

            for file in uploaded_files:
                st.write(f"📎 {file.name}")

    with col2:

        st.subheader("🚀 Screen Candidates")

        st.write(
            "Compare uploaded resumes against the job description."
        )

        analyse_clicked = st.button(
            "🔍 Analyse Candidates",
            type="primary",
            use_container_width=True,
            key="ui_analyse"
        )

        st.info(
            "AI-assisted screening with human review. "
            "Final hiring decisions remain with people."
        )

    rerank_clicked = False

    if extra_requirements:

        rerank_clicked = st.button(
            "↻ Rerank with Updated Requirements",
            use_container_width=True,
            key="ui_rerank"
        )

    return {
        "job_description": job_description,
        "uploaded_files": uploaded_files,
        "analyse_clicked": analyse_clicked,
        "extra_requirements": extra_requirements,
        "rerank_clicked": rerank_clicked
    }


def display_rankings(results):
    """Display leaderboard, score chart and candidate cards."""

    st.subheader("🏆 Candidate Leaderboard")

    if not results:
        st.info("No ranking results yet.")
        return

    sorted_results = sorted(
        results,
        key=lambda x: float(x.get("score", 0)),
        reverse=True
    )

    scores = [
        float(item.get("score", 0))
        for item in sorted_results
    ]

    top = sorted_results[0]

    # TOP CANDIDATE
    st.success(
        f"⭐ Top matching candidate: "
        f"{top.get('name', 'Unknown')} — "
        f"{float(top.get('score', 0)):.1f}% match"
    )

    # DASHBOARD METRICS
    col1, col2, col3 = st.columns(3)

    col1.metric(
        "👥 Candidates Screened",
        len(sorted_results)
    )

    col2.metric(
        "🎯 Highest Match",
        f"{max(scores):.1f}%"
    )

    col3.metric(
        "📊 Average Match",
        f"{sum(scores) / len(scores):.1f}%"
    )

    st.divider()

    # COMPARISON CHART
    st.markdown("### 📊 Candidate Score Comparison")

    chart_data = pd.DataFrame({
        "Candidate": [
            item.get("name", "Unknown")
            for item in sorted_results
        ],
        "Match Score (%)": scores
    })

    st.bar_chart(
        chart_data.set_index("Candidate"),
        height=280
    )

    st.divider()

    # INDIVIDUAL CANDIDATE CARDS
    st.markdown("### 👤 Candidate Performance")

    for index, item in enumerate(sorted_results):

        score = float(item.get("score", 0))

        name = item.get("name", "Unknown")

        matched = (
            item.get("matched_required_skills", [])
            + item.get("matched_preferred_skills", [])
        )

        with st.container(border=True):

            col1, col2 = st.columns([3, 1])

            with col1:

                st.markdown(
                    f"**#{index + 1}  {name}**"
                )

                st.caption(
                    f"Matched skills: {len(matched)}"
                )

            with col2:

                st.metric(
                    "Match Score",
                    f"{score:.1f}%"
                )

            st.progress(
                max(0.0, min(score / 100, 1.0))
            )

            missing = item.get(
                "missing_required_skills", []
            )

            if missing:

                st.caption(
                    "⚠️ Missing required skills: "
                    + ", ".join(missing)
                )

            else:

                st.caption(
                    "✅ All identified required skills matched"
                )


def display_candidate_details(results):
    """Show candidate skills, experience and ranking explanation."""

    st.subheader("🔎 Candidate Evaluation Details")

    if not results:
        st.info("Candidate details will appear after analysis.")
        return

    for item in results:

        name = item.get("name") or "Unknown candidate"

        rank = item.get("rank", "—")

        score = float(item.get("score", 0))

        with st.expander(
            f"#{rank}  {name} — {score:.1f}% match"
        ):

            left, right = st.columns(2)

            with left:

                st.markdown("**Matched Required Skills**")

                st.write(
                    _as_text(
                        item.get("matched_required_skills")
                    )
                )

                st.markdown("**Matched Preferred Skills**")

                st.write(
                    _as_text(
                        item.get("matched_preferred_skills")
                    )
                )

                st.markdown("**Relevant Experience**")

                st.write(
                    _experience_text(
                        item.get("relevant_experience")
                    )
                )

            with right:

                st.markdown("**Missing Required Skills**")

                st.write(
                    _as_text(
                        item.get("missing_required_skills")
                    )
                )

                st.markdown("**Other / Unmatched Experience**")

                st.write(
                    _experience_text(
                        item.get("irrelevant_experience")
                    )
                )

            if item.get("explanation"):

                st.markdown("**Ranking Explanation**")

                for reason in item["explanation"]:
                    st.write("- " + str(reason))

            if isinstance(item.get("score_breakdown"), dict):

                st.markdown("**Score Breakdown**")

                st.json(item["score_breakdown"])


def display_reports(reports):
    """Display individual candidate evaluation reports."""

    st.subheader("📑 Individual Evaluation Reports")

    if not reports:
        st.info("Reports will appear here after generation.")
        return

    if isinstance(reports, dict):

        report_items = list(reports.items())

    elif isinstance(reports, list):

        report_items = []

        for index, report in enumerate(reports, start=1):

            if isinstance(report, dict):

                label = report.get("name") or f"Candidate {index}"

                content = report.get(
                    "report",
                    report.get("content", report)
                )

            else:

                label = f"Candidate {index}"
                content = report

            report_items.append((label, content))

    else:

        report_items = [
            ("Evaluation Report", reports)
        ]

    for label, content in report_items:

        with st.expander(str(label)):

            if isinstance(content, (dict, list)):
                st.json(content)

            else:
                st.markdown(str(content))


def show_error(message):
    st.error(message)


def show_success(message):
    st.success(message)
