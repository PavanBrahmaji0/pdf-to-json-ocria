# LiteParse + OCRia-nano PDF Tester

Upload a PDF in the web UI (or send it to the API) to test LlamaIndex's local CPU OCR and layout pipeline (`LiteParse` + `ocria-nano`) and inspect extracted values, Markdown, tables, and layout blocks.

Digital PDFs are read from their native text layer; scanned or image-only pages are OCR'd locally on the CPU by `ocria-nano` (`ocria-nano@1.5.0`). Nothing leaves the machine (`127.0.0.1:8000`).

## Setup (one time)

```powershell
git clone https://github.com/PavanBrahmaji0/pdf-to-json-ocria.git
cd pdf-to-json-ocria
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
.venv\Scripts\lit models pull ocria-nano
```

## Run

Double-click `run.bat`, or run:

```powershell
.venv\Scripts\python.exe app.py
```

Then open <http://127.0.0.1:8000>.

- Click **Upload PDF** or drag and drop one or more PDF files.
- Choose **OCR Backend** (`ocria-nano`, `tesseract`, or `off`), **DPI** (`300`, `200`, `150`), optional **OCR Language**, and optional **PDF Password**, or click **Re-run selected PDF with current settings** to compare results.
- Inspect results across six tabs: **Output Values**, **Markdown**, **Tables**, **OCR & Layout**, **Raw Text**, and **JSON**.

## API

```bash
curl -F file=@path/to/document.pdf -F ocr_backend=ocria-nano -F dpi=300 http://127.0.0.1:8000/api/extract
```

- `GET /api/health` — returns LiteParse version and `ocria-nano` model status.
- `POST /api/models/pull` — pulls/verifies `ocria-nano` via `liteparse.models.pull("ocria-nano")`.
- `POST /api/extract` — accepts `file`, `password`, `ocr_backend`, `dpi`, and `ocr_language`.

## License

MIT — see [LICENSE](./LICENSE).
