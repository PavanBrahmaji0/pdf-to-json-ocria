"""Local web app: Upload PDF, test LiteParse + OCRia-nano, inspect extracted values.

Run:  .venv\\Scripts\\python.exe app.py      then open http://127.0.0.1:8000
API:  POST /api/extract  (multipart: file=<pdf>, password=<opt>, ocr_backend=<opt>, dpi=<opt>, ocr_language=<opt>) -> JSON
"""

from __future__ import annotations

from pathlib import Path

import liteparse
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import FileResponse, JSONResponse

from extractor import extract, get_ocria_model, ocria_installed, pull_ocria_model

MAX_BYTES = 50 * 1024 * 1024
STATIC = Path(__file__).parent / "static"

app = FastAPI(title="LiteParse + OCRia-nano Tester")


@app.get("/")
def index() -> FileResponse:
    return FileResponse(STATIC / "index.html")


@app.get("/api/health")
def health() -> dict:
    return {
        "ok": True,
        "liteparse_version": getattr(liteparse, "__version__", None),
        "ocria_nano_installed": ocria_installed(),
        "model": get_ocria_model(),
    }


@app.post("/api/models/pull")
async def pull_model() -> JSONResponse:
    try:
        model = await run_in_threadpool(pull_ocria_model)
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(500, f"Failed to pull ocria-nano: {exc}") from exc
    return JSONResponse({"ok": bool(model.get("complete")), "model": model})


@app.post("/api/extract")
async def extract_pdf(
    file: UploadFile = File(...),
    password: str = Form(""),
    ocr_backend: str = Form("ocria-nano"),
    dpi: int = Form(300),
    ocr_language: str = Form(""),
) -> JSONResponse:
    name = file.filename or "document.pdf"
    data = await file.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise HTTPException(413, "File is larger than 50 MB.")
    if not data.startswith(b"%PDF"):
        raise HTTPException(400, "That file is not a PDF.")
    try:
        result = await run_in_threadpool(
            extract,
            data,
            name,
            password or None,
            ocr_backend=ocr_backend,
            dpi=dpi,
            ocr_language=ocr_language or None,
        )
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    return JSONResponse(result)


if __name__ == "__main__":
    import uvicorn

    if not ocria_installed():
        print("WARNING: OCRia-nano model not found. Run once:  .venv\\Scripts\\lit models pull ocria-nano")
    print("Open http://127.0.0.1:8000")
    uvicorn.run(app, host="127.0.0.1", port=8000)
