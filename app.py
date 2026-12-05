import io
import json

import pandas as pd
import plotly.express as px
import streamlit as st

from src.nlp import extract_fir_text
from src.bob_client import analyze_fir_with_bob
from src.matcher import find_links
from src.analytics import (
    crime_summary,
    station_summary,
    mo_summary,
)


# =========================================================
# PAGE CONFIG
# =========================================================

st.set_page_config(
    page_title="FIR Intelligence",
    page_icon="🔎",
    layout="wide",
)


# =========================================================
# HELPERS
# =========================================================

def load_firs_from_json(uploaded_file):
    """Load FIR records from JSON."""

    data = json.load(uploaded_file)

    if isinstance(data, list):
        return data

    if isinstance(data, dict):

        if isinstance(data.get("firs"), list):
            return data["firs"]

        return [data]

    raise ValueError(
        "Invalid JSON format. Expected a list of FIRs "
        "or an object containing a 'firs' list."
    )


def clean_display_list(values):
    """Convert list/dict values into readable strings."""

    if not isinstance(values, list):
        return []

    result = []

    for value in values:

        if isinstance(value, dict):

            text = ", ".join(
                str(v)
                for v in value.values()
                if v is not None
            )

        else:

            text = str(value)

        if text.strip():
            result.append(text.strip())

    return result


def process_firs(firs):
    """Analyze FIRs using IBM Bob."""

    analyzed = []
    errors = []

    progress = st.progress(0)
    status = st.empty()

    total = len(firs)

    for index, fir in enumerate(firs, start=1):

        fir_id = fir.get(
            "fir_id",
            f"FIR-{index}"
        )

        status.write(
            f"Analyzing {fir_id} ({index}/{total})..."
        )

        try:

            text = extract_fir_text(fir)

            if not text:
                raise ValueError(
                    "No FIR narrative text found."
                )

            intelligence = analyze_fir_with_bob(
                text
            )

            result = {
                **fir,
                **intelligence,
                "fir_id": fir_id,
            }

            analyzed.append(result)

        except Exception as exc:

            errors.append({
                "fir_id": fir_id,
                "error": str(exc),
            })

        progress.progress(
            index / total
        )

    status.empty()
    progress.empty()

    return analyzed, errors


def create_download_json(firs):

    return json.dumps(
        firs,
        indent=2,
        ensure_ascii=False
    ).encode("utf-8")


def create_download_csv(firs):

    rows = []

    for fir in firs:

        row = {}

        for key, value in fir.items():

            if isinstance(value, list):

                row[key] = "; ".join(
                    str(item)
                    for item in value
                )

            elif isinstance(value, dict):

                row[key] = json.dumps(
                    value,
                    ensure_ascii=False
                )

            else:

                row[key] = value

        rows.append(row)

    return pd.DataFrame(
        rows
    ).to_csv(
        index=False
    ).encode("utf-8")


# =========================================================
# HEADER
# =========================================================

st.title(
    "🔎 FIR Intelligence & Crime Pattern Detector"
)

st.caption(
    "AI-powered FIR analysis, pattern detection and "
    "cross-case intelligence"
)


# =========================================================
# SIDEBAR
# =========================================================

with st.sidebar:

    st.header("📂 FIR Data")

    uploaded_file = st.file_uploader(
        "Upload FIR JSON",
        type=["json"],
        help="Upload a JSON file containing FIR records."
    )

    st.divider()

    st.info(
        "Upload a new JSON file to automatically "
        "analyze it."
    )


# =========================================================
# SESSION STATE
# =========================================================

if "processed_file_key" not in st.session_state:
    st.session_state.processed_file_key = None

if "analyzed_firs" not in st.session_state:
    st.session_state.analyzed_firs = []

if "analysis_errors" not in st.session_state:
    st.session_state.analysis_errors = []

if "selected_connection_fir" not in st.session_state:
    st.session_state.selected_connection_fir = None


# =========================================================
# FILE PROCESSING
# =========================================================

if uploaded_file is not None:

    file_bytes = uploaded_file.getvalue()

    file_key = (
        uploaded_file.name,
        hash(file_bytes)
    )

    if (
        st.session_state.processed_file_key
        != file_key
    ):

        try:

            firs = load_firs_from_json(
                io.BytesIO(file_bytes)
            )

            if not firs:

                st.error(
                    "The uploaded JSON contains no FIR records."
                )

                st.stop()

            analyzed, errors = process_firs(
                firs
            )

            st.session_state.analyzed_firs = analyzed

            st.session_state.analysis_errors = errors

            st.session_state.processed_file_key = file_key

            # Reset selected FIR for new upload
            st.session_state.selected_connection_fir = None

        except Exception as exc:

            st.error(
                f"Could not process the uploaded file: {exc}"
            )

            st.stop()


# =========================================================
# CURRENT DATA
# =========================================================

firs = st.session_state.analyzed_firs

errors = st.session_state.analysis_errors


if not firs and not errors:

    st.info(
        "👈 Upload a FIR JSON file from the sidebar to begin."
    )

    st.markdown(
        """
### FIR Intelligence

This system uses IBM Bob to:

- Analyze FIR narratives
- Categorize crimes
- Extract accused information
- Identify locations
- Extract modus operandi
- Detect related FIRs
- Generate downloadable intelligence
        """
    )

    st.stop()


# =========================================================
# ANALYSIS STATUS
# =========================================================

if errors:

    st.warning(
        f"{len(errors)} FIR(s) could not be analyzed."
    )

    with st.expander(
        "View analysis errors"
    ):

        for error in errors:

            st.error(
                f"{error['fir_id']}: "
                f"{error['error']}"
            )


if firs:

    st.success(
        f"IBM Bob successfully analyzed "
        f"{len(firs)} FIR(s)."
    )


# =========================================================
# TOP METRICS
# =========================================================

crime_counts = crime_summary(firs)

col1, col2, col3 = st.columns(3)

with col1:

    st.metric(
        "FIRs Analyzed",
        len(firs)
    )

with col2:

    st.metric(
        "Crime Categories",
        len(crime_counts)
    )

with col3:

    st.metric(
        "Stations",
        len(station_summary(firs))
    )


st.divider()


# =========================================================
# CRIME TYPE DISTRIBUTION
# =========================================================

st.header("📊 Crime Type Distribution")

if crime_counts:

    crime_df = pd.DataFrame(
        {
            "Crime Type": list(
                crime_counts.keys()
            ),
            "FIR Count": list(
                crime_counts.values()
            ),
        }
    )

    crime_df = crime_df.sort_values(
        "FIR Count",
        ascending=False
    )

    fig = px.bar(
        crime_df,
        x="Crime Type",
        y="FIR Count",
        title="FIRs by Crime Type",
        text="FIR Count"
    )

    fig.update_traces(
        textposition="outside"
    )

    fig.update_layout(
        xaxis_title="Crime Type",
        yaxis_title="Number of FIRs",
        xaxis_tickangle=-30
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

else:

    st.info(
        "No crime categories available."
    )


# =========================================================
# POLICE STATION ANALYSIS
# =========================================================

st.header("📍 FIR Distribution by Police Station")

station_counts = station_summary(
    firs
)

if station_counts:

    station_df = pd.DataFrame(
        {
            "Police Station": list(
                station_counts.keys()
            ),
            "FIR Count": list(
                station_counts.values()
            ),
        }
    )

    station_df = station_df.sort_values(
        "FIR Count",
        ascending=False
    )

    fig = px.bar(
        station_df,
        x="Police Station",
        y="FIR Count",
        title="FIRs by Police Station",
        text="FIR Count"
    )

    fig.update_traces(
        textposition="outside"
    )

    fig.update_layout(
        xaxis_tickangle=-30
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

else:

    st.info(
        "No police station information available."
    )


# =========================================================
# MODUS OPERANDI
# =========================================================

st.header("🧠 Modus Operandi Analysis")

mo_counts = mo_summary(
    firs
)

if mo_counts:

    mo_df = pd.DataFrame(
        {
            "Modus Operandi": list(
                mo_counts.keys()
            ),
            "Occurrences": list(
                mo_counts.values()
            ),
        }
    )

    mo_df = mo_df.sort_values(
        "Occurrences",
        ascending=False
    )

    st.dataframe(
        mo_df,
        use_container_width=True,
        hide_index=True
    )

else:

    st.info(
        "No modus operandi information found."
    )


# =========================================================
# CROSS-FIR CONNECTION SEARCH
# =========================================================

st.header("🔗 Cross-FIR Connection Search")

st.caption(
    "Select a specific FIR to investigate possible "
    "connections with other FIRs."
)

if firs:

    fir_options = [
        fir.get(
            "fir_id",
            f"FIR-{index + 1}"
        )
        for index, fir in enumerate(firs)
    ]

    selected_fir_id = st.selectbox(
        "Select FIR to investigate",
        fir_options,
        key="selected_connection_fir"
    )

    check_connections = st.button(
        "🔎 Check Cross-FIR Connections",
        type="primary"
    )

    if check_connections:

        selected_fir = next(
            (
                fir
                for fir in firs
                if fir.get("fir_id")
                == selected_fir_id
            ),
            None
        )

        if selected_fir:

            # Calculate links only when requested
            links = find_links(
                firs,
                target_fir_id=selected_fir_id
            )

            if links:

                st.success(
                    f"Found {len(links)} related FIR(s) "
                    f"for {selected_fir_id}."
                )

                for link in links:

                    related_id = (
                        link["fir_b"]
                        if link["fir_a"]
                        == selected_fir_id
                        else link["fir_a"]
                    )

                    related_fir = next(
                        (
                            fir
                            for fir in firs
                            if fir.get("fir_id")
                            == related_id
                        ),
                        {}
                    )

                    common_accused = link.get(
                        "common_accused",
                        []
                    )

                    similar_mo = link.get(
                        "similar_mo",
                        []
                    )

                    with st.container(
                        border=True
                    ):

                        st.subheader(
                            f"{selected_fir_id}  ↔  {related_id}"
                        )

                        if common_accused:

                            st.markdown(
                                "**Common / Similar Accused**"
                            )

                            for accused in common_accused:

                                st.write(
                                    f"• {accused}"
                                )

                        if similar_mo:

                            st.markdown(
                                "**Similar Modus Operandi**"
                            )

                            for mo in similar_mo:

                                st.write(
                                    f"• {mo}"
                                )

                        st.markdown(
                            "**Related FIR Details**"
                        )

                        st.write(
                            f"Crime Type: "
                            f"{related_fir.get('crime_type', 'Unknown')}"
                        )

                        locations = clean_display_list(
                            related_fir.get(
                                "locations",
                                []
                            )
                        )

                        if locations:

                            st.write(
                                "Locations: "
                                + ", ".join(locations)
                            )

            else:

                st.info(
                    f"No meaningful cross-FIR connections "
                    f"were detected for {selected_fir_id}."
                )


# =========================================================
# FIR INTELLIGENCE
# =========================================================

st.header("📋 FIR Intelligence")

for index, fir in enumerate(
    firs,
    start=1
):

    fir_id = fir.get(
        "fir_id",
        f"FIR-{index}"
    )

    crime_type = fir.get(
        "crime_type",
        "Other"
    )

    with st.expander(
        f"{fir_id} — {crime_type}"
    ):

        col1, col2 = st.columns(2)

        with col1:

            st.markdown(
                "**Crime Type**"
            )

            st.write(
                crime_type
            )

            st.markdown(
                "**Accused**"
            )

            accused = clean_display_list(
                fir.get(
                    "accused",
                    []
                )
            )

            if accused:

                for item in accused:

                    st.write(
                        f"• {item}"
                    )

            else:

                st.write(
                    "No accused information available."
                )

            st.markdown(
                "**Locations**"
            )

            locations = clean_display_list(
                fir.get(
                    "locations",
                    []
                )
            )

            if locations:

                for item in locations:

                    st.write(
                        f"• {item}"
                    )

            else:

                st.write(
                    "No location information available."
                )

        with col2:

            st.markdown(
                "**Victim Profile**"
            )

            st.write(
                fir.get(
                    "victim_profile",
                    "Unknown"
                )
            )

            st.markdown(
                "**Modus Operandi**"
            )

            modus = clean_display_list(
                fir.get(
                    "modus_operandi",
                    []
                )
            )

            if modus:

                for item in modus:

                    st.write(
                        f"• {item}"
                    )

            else:

                st.write(
                    "No modus operandi information available."
                )

            st.markdown(
                "**Evidence**"
            )

            evidence = clean_display_list(
                fir.get(
                    "evidence",
                    []
                )
            )

            if evidence:

                for item in evidence:

                    st.write(
                        f"• {item}"
                    )

            else:

                st.write(
                    "No evidence information available."
                )

        original_text = extract_fir_text(
            fir
        )

        if original_text:

            st.markdown(
                "**Original FIR Narrative**"
            )

            st.text_area(
                "Narrative",
                original_text,
                height=150,
                key=f"narrative_{index}",
                disabled=True
            )


# =========================================================
# DOWNLOAD RESULTS
# =========================================================

st.divider()

st.header("📥 Download Results")

col1, col2 = st.columns(2)

with col1:

    st.download_button(
        label="⬇️ Download JSON",
        data=create_download_json(
            firs
        ),
        file_name="fir_analysis_results.json",
        mime="application/json"
    )

with col2:

    st.download_button(
        label="⬇️ Download CSV",
        data=create_download_csv(
            firs
        ),
        file_name="fir_analysis_results.csv",
        mime="text/csv"
    )