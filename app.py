
import streamlit as st
import uuid

# Page configuration
st.set_page_config(
    page_title="AI Resume Screening System",
    page_icon="📄",
    layout="wide"
)

# Member 4: Frontend
from ui import (
    render_inputs,
    display_rankings,
    display_candidate_details,
    display_reports,
    show_error,
    show_success
)

# Member 1: Resume extraction
from resume_parser import extract_text
from extractor import extract_candidate

# Member 2: Candidate ranking
from ranking_agent import rank_candidates

# Member 3: Report generation
from report_agent import generate_report


# --------------------------------
# SESSION STATE
# --------------------------------

if "candidates" not in st.session_state:
    st.session_state.candidates = []

if "ranking_results" not in st.session_state:
    st.session_state.ranking_results = []

if "reports" not in st.session_state:
    st.session_state.reports = []

if "job_description" not in st.session_state:
    st.session_state.job_description = ""


# --------------------------------
# FRONTEND INPUTS
# --------------------------------

inputs = render_inputs()

job_description = inputs["job_description"]

uploaded_files = inputs["uploaded_files"]

analyse_clicked = inputs["analyse_clicked"]

extra_requirements = inputs["extra_requirements"]

rerank_clicked = inputs["rerank_clicked"]


# --------------------------------
# RESUME PROCESSING
# MEMBER 1
# --------------------------------

if analyse_clicked:

    if not job_description.strip():

        show_error("Please enter a job description.")

    elif not uploaded_files:

        show_error("Please upload at least one resume.")

    else:

        candidates = []

        errors = []

        st.session_state.ranking_results = []

        st.session_state.reports = []

        with st.spinner("Extracting resume information..."):

            for file in uploaded_files:

                try:

                    file_bytes = file.getvalue()

                    # Extract text from PDF or DOCX
                    resume_text = extract_text(
                        file_bytes,
                        file.name
                    )

                    # Extract candidate information using Gemini
                    candidate = extract_candidate(
                        resume_text
                    )

                    if candidate:

                        candidate["_candidate_id"] = str(uuid.uuid4())

                        candidate["_source_file"] = file.name

                        candidates.append(candidate)

                    else:

                        errors.append(
                            f"{file.name}: No candidate information extracted."
                        )

                except Exception as error:

                    errors.append(
                        f"{file.name}: {str(error)}"
                    )

        if candidates:

            st.session_state.candidates = candidates

            st.session_state.job_description = job_description

            show_success(
                f"Successfully processed {len(candidates)} resumes!"
            )

        else:

            st.session_state.candidates = []

            show_error(
                "No candidate information could be extracted."
            )

        if errors:

            st.warning("Some resumes could not be processed:")

            for error in errors:
                st.write("- " + error)


# --------------------------------
# CANDIDATE RANKING
# MEMBER 2
# --------------------------------

if analyse_clicked and st.session_state.candidates:

    with st.spinner("Ranking candidates..."):

        try:

            results = rank_candidates(
                candidates=st.session_state.candidates,
                job_description=job_description,
                extra_requirements={
                    "required": extra_requirements
                }
            )

            # Preserve candidate identity and source file.
            candidate_lookup = {
                candidate["_candidate_id"]: candidate
                for candidate in st.session_state.candidates
            }

            for result in results:

                matching_candidate = next(
                    (
                        candidate
                        for candidate in st.session_state.candidates
                        if candidate.get("name") == result.get("name")
                        and candidate.get("_candidate_id") not in {
                            item.get("_candidate_id")
                            for item in []
                        }
                    ),
                    None
                )

                # Match duplicate names using the original candidate order
                # when necessary.
                if matching_candidate is None:
                    continue

                result["_candidate_id"] = matching_candidate["_candidate_id"]

                result["_source_file"] = matching_candidate["_source_file"]

            st.session_state.ranking_results = results

        except Exception as error:

            show_error(
                f"Ranking failed: {error}"
            )


# --------------------------------
# RERANK CANDIDATES
# --------------------------------

if rerank_clicked:

    if not st.session_state.candidates:

        show_error("Please analyse resumes first.")

    elif not job_description.strip():

        show_error("Please enter a job description.")

    else:

        with st.spinner("Updating candidate rankings..."):

            try:

                results = rank_candidates(
                    candidates=st.session_state.candidates,
                    job_description=job_description,
                    extra_requirements={
                        "required": extra_requirements
                    }
                )

                for result in results:

                    matching_candidate = next(
                        (
                            candidate
                            for candidate in st.session_state.candidates
                            if candidate.get("name") == result.get("name")
                        ),
                        None
                    )

                    if matching_candidate:
                        result["_candidate_id"] = matching_candidate["_candidate_id"]

                st.session_state.ranking_results = results

                st.session_state.reports = []

                st.session_state.job_description = job_description

                show_success("Candidate rankings updated!")

            except Exception as error:

                show_error(
                    f"Reranking failed: {error}"
                )


# --------------------------------
# DISPLAY RANKINGS
# MEMBER 2
# --------------------------------

if st.session_state.ranking_results:

    st.divider()

    st.header("Candidate Rankings")

    display_rankings(
        st.session_state.ranking_results
    )

    st.header("Candidate Details")

    display_candidate_details(
        st.session_state.ranking_results
    )


# --------------------------------
# REPORT GENERATION
# MEMBER 3
# --------------------------------

if st.session_state.ranking_results:

    if st.button(
        "Generate Candidate Reports",
        type="primary"
    ):

        reports = []

        candidate_lookup = {
            candidate["_candidate_id"]: candidate
            for candidate in st.session_state.candidates
        }

        with st.spinner("Generating candidate reports..."):

            for result in st.session_state.ranking_results:

                candidate = candidate_lookup.get(
                    result.get("_candidate_id")
                )

                if candidate is None:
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

                    show_error(
                        f"Report generation failed for "
                        f"{candidate.get('name', 'Unknown')}: {error}"
                    )

            st.session_state.reports = reports

            if reports:

                show_success(
                    f"Generated {len(reports)} candidate reports!"
                )


# --------------------------------
# DISPLAY REPORTS
# --------------------------------

if st.session_state.reports:

    st.divider()

    st.header("Generated Reports")

    display_reports(
        st.session_state.reports
    )


# --------------------------------
# FOOTER
# --------------------------------

st.divider()

st.caption(
    "AI Resume Screening System | Developed by Team"
)
