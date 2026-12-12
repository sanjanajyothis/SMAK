
import streamlit as st

from ui import (
    render_inputs,
    display_agent_tracker,
    display_rankings,
    display_candidate_details,
    display_reports,
    show_error,
    show_success
)

from resume_parser import extract_text
from extractor import extract_candidate
from ranking_agent import rank_candidates
from report_agent import generate_report
from decision_agent import make_screening_decision


# ----------------------------------
# PAGE CONFIGURATION
# ----------------------------------

st.set_page_config(
    page_title="AI Resume Screening",
    page_icon="📄",
    layout="wide"
)


# ----------------------------------
# SESSION STATE
# ----------------------------------

if "candidates" not in st.session_state:
    st.session_state.candidates = []

if "ranking_results" not in st.session_state:
    st.session_state.ranking_results = []

if "reports" not in st.session_state:
    st.session_state.reports = []

if "ai_decisions" not in st.session_state:
    st.session_state.ai_decisions = []

if "agent_status" not in st.session_state:

    st.session_state.agent_status = {
        "extraction": False,
        "matching": False,
        "ranking": False,
        "reporting": False
    }

if "job_description" not in st.session_state:
    st.session_state.job_description = ""


# ----------------------------------
# INPUTS
# ----------------------------------

inputs = render_inputs()

job_description = inputs["job_description"]
uploaded_files = inputs["uploaded_files"]
analyse_clicked = inputs["analyse_clicked"]
extra_requirements = inputs["extra_requirements"]
rerank_clicked = inputs["rerank_clicked"]


# ----------------------------------
# ANALYSE RESUMES
# ----------------------------------

if analyse_clicked:

    st.session_state.candidates = []
    st.session_state.ranking_results = []
    st.session_state.reports = []
    st.session_state.ai_decisions = []

    st.session_state.agent_status = {
        "extraction": False,
        "matching": False,
        "ranking": False,
        "reporting": False
    }

    if not job_description.strip():

        show_error("Please enter a job description.")

    elif not uploaded_files:

        show_error("Please upload at least one resume.")

    else:

        candidates = []
        errors = []

        with st.spinner("Extraction Agent is processing resumes..."):

            for file in uploaded_files:

                try:

                    resume_text = extract_text(
                        file.getvalue(),
                        file.name
                    )

                    candidate = extract_candidate(resume_text)

                    if candidate:

                        candidate["_source_file"] = file.name
                        candidates.append(candidate)

                    else:

                        errors.append(
                            f"{file.name}: No candidate details extracted."
                        )

                except Exception as error:

                    errors.append(f"{file.name}: {error}")

        st.session_state.candidates = candidates

        if candidates:

            st.session_state.agent_status["extraction"] = True

            st.session_state.job_description = job_description

            show_success(
                f"Extraction Agent processed {len(candidates)} resume(s)."
            )

        else:

            show_error("No candidate information could be extracted.")

        for error in errors:
            st.warning(error)

        # MATCHING AND RANKING

        if candidates:

            try:

                with st.spinner("Matching and Ranking Agents are working..."):

                    results = rank_candidates(
                        candidates=candidates,
                        job_description=job_description,
                        extra_requirements={
                            "required": extra_requirements
                        }
                    )

                st.session_state.ranking_results = results

                st.session_state.agent_status["matching"] = True
                st.session_state.agent_status["ranking"] = True

                show_success("Candidate matching and ranking completed!")

            except Exception as error:

                show_error(f"Ranking failed: {error}")


# ----------------------------------
# RERANK CANDIDATES
# ----------------------------------

if rerank_clicked:

    if not st.session_state.candidates:

        show_error("Please analyse resumes first.")

    elif not job_description.strip():

        show_error("Please enter a job description.")

    else:

        try:

            with st.spinner("Updating candidate rankings..."):

                results = rank_candidates(
                    candidates=st.session_state.candidates,
                    job_description=job_description,
                    extra_requirements={
                        "required": extra_requirements
                    }
                )

            st.session_state.ranking_results = results
            st.session_state.reports = []
            st.session_state.ai_decisions = []

            st.session_state.agent_status["matching"] = True
            st.session_state.agent_status["ranking"] = True
            st.session_state.agent_status["reporting"] = False

            st.session_state.job_description = job_description

            show_success("Candidate rankings updated!")

        except Exception as error:

            show_error(f"Reranking failed: {error}")


# ----------------------------------
# AGENT WORKFLOW TRACKER
# ----------------------------------

st.divider()

display_agent_tracker(
    st.session_state.agent_status
)


# ----------------------------------
# RANKINGS AND DETAILS
# ----------------------------------

if st.session_state.ranking_results:

    st.divider()

    display_rankings(
        st.session_state.ranking_results
    )

    st.divider()

    display_candidate_details(
        st.session_state.ranking_results
    )


# ----------------------------------
# REPORT GENERATION
# ----------------------------------

if st.session_state.ranking_results:

    st.divider()

    if st.button(
        "📑 Generate Candidate Reports",
        type="primary",
        use_container_width=True
    ):

        reports = []
        report_errors = []

        with st.spinner("Reporting Agent is generating reports..."):

            for result in st.session_state.ranking_results:

                candidate = next(
                    (
                        item for item in st.session_state.candidates
                        if item.get("name") == result.get("name")
                    ),
                    None
                )

                if candidate is None:

                    report_errors.append(
                        f"Could not find candidate: {result.get('name')}"
                    )
                    continue

                try:

                    report = generate_report(
                        candidate,
                        result,
                        st.session_state.job_description
                    )

                    reports.append({
                        "name": candidate.get("name", "Unknown"),
                        "report": report
                    })

                except Exception as error:

                    report_errors.append(
                        f"{candidate.get('name', 'Unknown')}: {error}"
                    )

        st.session_state.reports = reports

        st.session_state.agent_status["reporting"] = (
            len(reports) == len(st.session_state.ranking_results)
            and len(reports) > 0
        )

        if reports:

            show_success(
                f"Reporting Agent generated {len(reports)} report(s)."
            )

        for error in report_errors:
            st.warning(error)


# ----------------------------------
# AI DECISION AGENT
# ----------------------------------

if st.session_state.ranking_results:

    st.divider()

    st.header("🤖 AI Decision Agent")

    st.write(
        "The AI Decision Agent evaluates candidate screening results "
        "and provides an independent recommendation."
    )

    if st.button(
        "Run AI Screening Decisions",
        type="primary",
        use_container_width=True
    ):

        decisions = []
        decision_errors = []

        with st.spinner("AI Decision Agent is evaluating candidates..."):

            for result in st.session_state.ranking_results:

                candidate = next(
                    (
                        item for item in st.session_state.candidates
                        if item.get("name") == result.get("name")
                    ),
                    None
                )

                if candidate is None:

                    decision_errors.append(
                        f"Candidate not found: {result.get('name')}"
                    )
                    continue

                try:

                    decision = make_screening_decision(
                        candidate,
                        result,
                        st.session_state.job_description
                    )

                    decisions.append({
                        "name": candidate.get("name", "Unknown"),
                        "decision": decision
                    })

                except Exception as error:

                    decision_errors.append(
                        f"{result.get('name', 'Unknown')}: {error}"
                    )

        st.session_state.ai_decisions = decisions

        if decisions:

            show_success(
                f"AI Decision Agent evaluated {len(decisions)} candidate(s)."
            )

        for error in decision_errors:
            st.warning(error)


# ----------------------------------
# DISPLAY AI DECISIONS
# ----------------------------------

if st.session_state.ai_decisions:

    st.divider()

    st.subheader("AI Screening Recommendations")

    for item in st.session_state.ai_decisions:

        decision = item["decision"]

        with st.container(border=True):

            st.markdown(f"### {item['name']}")

            if decision["decision"] == "Shortlist":

                st.success("Recommendation: Shortlist")

            elif decision["decision"] == "Manual Review":

                st.warning("Recommendation: Manual Review")

            else:

                st.error("Recommendation: Not Shortlisted")

            st.write("**Reason:**")
            st.write(decision["reason"])

            st.write("**Strengths:**")

            for strength in decision["strengths"]:
                st.write(f"• {strength}")

            st.write("**Concerns:**")

            if decision["concerns"]:

                for concern in decision["concerns"]:
                    st.write(f"• {concern}")

            else:

                st.write("No specific concerns identified.")

            st.info(
                "Human review is required before making any recruitment decision."
            )


# ----------------------------------
# DISPLAY REPORTS
# ----------------------------------

if st.session_state.reports:

    st.divider()

    display_reports(
        st.session_state.reports
    )


# ----------------------------------
# FOOTER
# ----------------------------------

st.divider()

st.caption(
    "AI Resume Screening System | AI Decision Agent | "
    "Multi-Stage Screening Workflow | Human-reviewed results"
)
