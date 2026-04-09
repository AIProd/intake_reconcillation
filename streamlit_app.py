from __future__ import annotations

import json
import tempfile
from pathlib import Path

import streamlit as st

from app.pipeline import IntakeReconciliationPipeline


st.set_page_config(page_title="Patient Intake Reconciliation", layout="wide")

st.title("Patient Intake PDF → Structured Reconciliation")
st.caption(
    "Upload a patient intake PDF or scanned form to extract meds, allergies, PMH, symptom history, source evidence, and a review-ready note draft."
)

parser_backend = st.selectbox(
    "Document parsing backend",
    options=["docling", "local_ocr"],
    index=0,
    help=(
        "Docling is the recommended reusable open-source base. "
        "Use local_ocr only when you want the lightweight fallback."
    ),
)

uploaded_file = st.file_uploader("Upload intake PDF", type=["pdf"])

if uploaded_file is not None:
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
        tmp_file.write(uploaded_file.getvalue())
        temp_path = tmp_file.name

    if st.button("Run extraction", type="primary"):
        with st.spinner("Processing PDF..."):
            pipeline = IntakeReconciliationPipeline(parser_backend=parser_backend)
            result = pipeline.run(temp_path)

        st.success("Extraction complete")
        st.info(f"Parser backend used: {result.parser_backend}")

        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Quality flags")
            if result.quality_flags:
                for flag in result.quality_flags:
                    st.warning(flag)
            else:
                st.info("No major quality flags.")

            st.subheader("Parser notes")
            for note in result.parser_notes:
                st.write(f"- {note}")

            st.subheader("Raw parsed text preview")
            st.text_area(
                "Parsed Text",
                value=result.raw_text_preview,
                height=400,
            )

        with col2:
            st.subheader("Note draft")
            st.text_area(
                "Review-ready note draft",
                value=result.note_draft,
                height=400,
            )

        st.subheader("Structured JSON")
        st.json(result.model_dump())

        st.download_button(
            label="Download JSON",
            data=json.dumps(result.model_dump(), indent=2),
            file_name=f"{Path(uploaded_file.name).stem}_reconciliation.json",
            mime="application/json",
        )
