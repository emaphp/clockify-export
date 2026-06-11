# AGENTS.md

## Project

Parses Clockify PDF summary reports and exports structured data. Three source files:

- `main.py` — CLI entry point (argparse). Positional `pdf_file`, optional `--xlsx OUTPUT`.
- `parser.py` — PDF parsing with pdfplumber. Uses word-level x/y positions to detect sections and hierarchy. Key export: `parse_pdf(path) -> ClockifyReport`, `time_to_decimal(str) -> float`.
- `exporter.py` — XLSX generation with openpyxl. Key export: `export_xlsx(report, path)`.

## Commands

```bash
uv run main.py <pdf_file>              # pretty-print to stdout
uv run main.py <pdf_file> --xlsx out   # export to XLSX (no stdout output)
uv sync                                 # install dependencies
```

No test suite, linter, or typecheck is configured.

## Parsing notes

- PDF parsing relies on word coordinates (`x0`, `top`) not plain text. The `X_PROJECT_DETAIL = 35` threshold in `parser.py` distinguishes project rows from description rows in the detailed list — changing it may break hierarchy detection.
- Multi-line entries (e.g., descriptions that wrap across lines) are handled by appending continuation lines to the previous entry.
- The PDFs are Clockify "Summary report" format with sections: Summary, Project, Description, and a Project/Description table. Other Clockify report types are not supported.
