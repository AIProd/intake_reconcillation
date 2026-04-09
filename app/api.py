from __future__ import annotations

import tempfile
from pathlib import Path

from fastapi import FastAPI, File, Form, HTTPException, UploadFile

from app.pipeline import IntakeReconciliationPipeline


app = FastAPI(
    title="Patient Intake Reconciliation API",
    description="Upload an intake PDF and receive structured reconciliation JSON.",
    version="0.2.0",
)


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/extract")
def extract(
    file: UploadFile = File(...),
    parser_backend: str = Form(default="docling"),
) -> dict:
    suffix = Path(file.filename or "upload.pdf").suffix.lower()
    if suffix != ".pdf":
        raise HTTPException(status_code=400, detail="Only PDF files are supported in this demo.")

    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
            tmp_file.write(file.file.read())
            tmp_path = tmp_file.name

        pipeline = IntakeReconciliationPipeline(parser_backend=parser_backend)
        result = pipeline.run(tmp_path)
        return result.model_dump()
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
