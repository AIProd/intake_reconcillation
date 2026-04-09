# Patient Intake PDF → Structured Reconciliation

A reusable demo/service template for turning a patient intake PDF or scanned form into:

- medications
- allergies
- past medical history (PMH)
- symptom history
- normalized terms
- confidence scores
- source snippets
- review-ready JSON
- intake note draft

## Positioning

Do **not** sell this as “AI reads PDFs”. That is weak and crowded.

Sell it as:

> AI-assisted intake reconciliation for clinics: upload patient intake PDFs and get structured meds, allergies, PMH, and symptom history with confidence and source evidence for staff review.

That is better because it maps to a real workflow and keeps a human reviewer in the loop.

## What changed in this version

This starter is no longer built around a scratch OCR stack alone.
It now supports a **swappable document parser layer**:

- **`docling`** → recommended default base
- **`local_ocr`** → lightweight fallback using PyMuPDF + OCRmyPDF/Tesseract

The real lesson is simple:

- do **not** build document parsing from scratch unless you enjoy wasting time
- do **not** blindly adopt a repo and pretend it solves clinic workflows
- reuse open-source parsing/OCR, then build your differentiation in the healthcare layer

## Best open-source starting points

### 1. Docling — recommended default base

Use this when you want the cleanest reusable foundation.

Why:
- MIT-licensed
- active project
- supports PDF and other document formats
- exports structured representations such as Markdown and lossless JSON
- better long-term foundation than hand-rolled OCR

In this starter, `docling` is the default parser backend.

### 2. CocoIndex patient intake extraction — closest direct example

Useful if you want a reference pipeline specifically for intake extraction.

Why not use it unchanged:
- it is mainly an extraction example, not a full reviewer/reconciliation product
- you still need your own review UI, normalization layer, and note drafting

### 3. Chandra — strongest “wow” parser for ugly forms

Use this if your forms are messy, checkbox-heavy, or handwritten.

Why it is not wired into this starter:
- more moving parts
- you still need to layer your own clinic schema and reviewer workflow
- stronger for OCR/form understanding, but not the simplest catalogue base

## Architecture

1. **Document parser layer**
   - `docling` by default
   - `local_ocr` fallback if you want minimal dependencies
2. **Schema-bound extraction**
   - OpenAI extraction into a fixed intake schema
3. **Deterministic normalization**
   - YAML synonym dictionaries + RapidFuzz
4. **Evidence-linked review output**
   - confidence + source evidence per item
5. **Human review note draft**
   - a reviewer-facing intake reconciliation summary

## Why this structure is better than scratch

Because the real value is not “can we OCR a PDF”.
The value is:
- extracting the right fields
- normalizing clinical terms
- surfacing confidence and evidence
- presenting a safe review-ready output
- making the workflow look like something a clinic could actually care about

## Recommended demo flow

1. Upload ugly intake PDF / scanned form
2. Show parsed text preview
3. Show extracted JSON
4. Show normalized meds / allergies / PMH / symptoms
5. Show confidence and evidence snippets
6. Show review-ready intake note draft
7. Say clearly: **human-in-the-loop reconciliation, not blind auto-writeback**

## Install

### Python packages

```bash
pip install -r requirements.txt
```

### System requirements for `local_ocr`

If you use the `local_ocr` backend, install these as well.

#### macOS

```bash
brew install tesseract ghostscript
```

#### Ubuntu / Debian

```bash
sudo apt-get update
sudo apt-get install -y tesseract-ocr ghostscript
```

#### Windows

- Install **Tesseract 64-bit**
- Install **Ghostscript 64-bit**
- Ensure both are on `PATH`

## Configure

Create `.env`:

```env
OPENAI_API_KEY=your_key_here
OPENAI_MODEL=gpt-5.2
OCR_LANG=eng
FUZZY_MATCH_THRESHOLD=88
PARSER_BACKEND=docling
```

## Run Streamlit demo

```bash
streamlit run streamlit_app.py
```

## Run API

```bash
uvicorn app.api:app --reload
```

Then open:

- Swagger docs: `http://127.0.0.1:8000/docs`
- Health: `http://127.0.0.1:8000/health`

## Sample API call

```bash
curl -X POST "http://127.0.0.1:8000/extract" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "parser_backend=docling" \
  -F "file=@sample_intake.pdf"
```

## What this starter does not pretend to solve

- perfect handwriting OCR
- production EMR writeback
- PHI-safe storage and audit logging
- specialty-specific normalization beyond the starter dictionaries
- evaluation and QA at production standards

If you need stronger handling of handwritten or checkbox-heavy forms, test Chandra or a managed form parser. If you need healthcare-grade downstream storage and APIs, map the reviewed output into a FHIR target such as Medplum.

## Production upgrade path

1. Add reviewer actions: accept / edit / reject
2. Add specialty packs: neurology, oncology, primary care
3. Add FHIR / Athena / Medplum mapping
4. Add gold-set evaluation and regression checks
5. Add audit trail and secure storage
6. Add stronger OCR/form parsing for messy documents

## Commercial packaging advice

The winning offer is not:
- “I built a PDF extraction bot.”

The better offer is:
- “I build AI-assisted intake reconciliation workflows for clinics, with structured extraction, normalization, evidence, and staff review.”

That sounds more credible because it is more credible.
