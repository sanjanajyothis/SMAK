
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
        background: #f3f6fb;
        border: 1px solid #e3e9f2;
        padding: 12px;
        border-radius: 12px;
    }
    </style>
    """, unsafe_allow_html=True)

    st.title("📄 AI Resume Screening System")

    st.caption(
        "Evidence-based candidate matching, ranking and evaluation"
    )

    with st.sidebar:

        st.header("Job description")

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

        st.subheader("Update requirements")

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

        st.subheader("Upload resumes")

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

        st.subheader("Screen candidates")

        st.write(
            "Compare uploaded resumes against the job description."
        )

        analyse_clicked = st.button(
            "🔍 Analyse candidates",
            type="primary",
            use_container_width=True,
            key="ui_analyse"
        )

        st.info(
            "The system supports human review. "
            "It should not make automatic hiring decisions."
        )

    rerank_clicked = False

    if extra_requirements:

        rerank_clicked = st.button(
            "↻ Rerank with updated requirements",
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
    """Display candidate ranking results."""

    st.subheader("Candidate rankings")

    if not results:

        st.info("No ranking results yet.")
        return

    rows = []

    for item in results:

        matched = (
            item.get("matched_required_skills", [])
            + item.get("matched_preferred_skills", [])
        )

        rows.append({

            "Rank": item.get("rank", "—"),

            "Candidate": item.get("name") or "Unknown candidate",

            "Match score": f'{float(item.get("score", 0)):.1f}%',

            "Matched skills": _as_text(matched),

            "Missing required skills": _as_text(
                item.get("missing_required_skills")
            )
        })

    st.dataframe(
        pd.DataFrame(rows),
        use_container_width=True,
        hide_index=True
    )

    scores = [
        float(item.get("score", 0))
        for item in results
    ]

    a, b, c = st.columns(3)

    a.metric("Candidates evaluated", len(results))

    b.metric(
        "Top match score",
        f"{max(scores):.1f}%"
    )

    c.metric(
        "Average match score",
        f"{sum(scores) / len(scores):.1f}%"
    )


def display_candidate_details(results):
    """Show candidate skills, experience and ranking explanation."""

    st.subheader("Candidate evaluation details")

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

                st.markdown("**Matched required skills**")

                st.write(
                    _as_text(
                        item.get("matched_required_skills")
                    )
                )

                st.markdown("**Matched preferred skills**")

                st.write(
                    _as_text(
                        item.get("matched_preferred_skills")
                    )
                )

                st.markdown("**Relevant experience**")

                st.write(
                    _experience_text(
                        item.get("relevant_experience")
                    )
                )

            with right:

                st.markdown("**Missing required skills**")

                st.write(
                    _as_text(
                        item.get("missing_required_skills")
                    )
                )

                st.markdown("**Other / unmatched experience**")

                st.write(
                    _experience_text(
                        item.get("irrelevant_experience")
                    )
                )

            if item.get("explanation"):

                st.markdown("**Ranking explanation**")

                for reason in item["explanation"]:
                    st.write("- " + str(reason))

            if isinstance(item.get("score_breakdown"), dict):

                st.markdown("**Score breakdown**")

                st.json(item["score_breakdown"])


def display_reports(reports):
    """Display individual candidate evaluation reports."""

    st.subheader("Individual evaluation reports")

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
            ("Evaluation report", reports)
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
