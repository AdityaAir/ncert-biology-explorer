# NCERT Biology Dataset Explorer

A simple Python script to explore and verify Class 11 and Class 12
NCERT Biology PDFs for the RAG Under Pressure project.

## Requirements

- Python 3.12.10
- PyMuPDF

## Installation

```bash
python3.12 -m pip install pymupdf
```

## Input Files

- NCERT_RAG_DATA/ containing Class_11 and Class_12 folders.
- manifest.json from the original project's data folder.
- pages.jsonl from the original project's data folder.

## How to Run

Replace the paths below with your local file locations.

```bash
python3.12 explore_dataset.py --pdf-dir /path/to/NCERT_RAG_DATA --manifest /path/to/manifest.json --pages /path/to/pages.jsonl
```

## What the script checks

- Number of PDFs and physical pages in each class.
- Page counts against the manifest.
- Missing PDF files.
- Duplicate Page IDs and missing or duplicate page positions.

## Results

| Class | PDFs | Pages |
|-------|------|-------|
| 11 | 19 | 252 |
| 12 | 13 | 228 |
| Total | 32 | 480 |

All 480 Page IDs were unique. No missing or duplicate page
positions were found.

## Missing File Test

I ran the script with an empty PDF directory while keeping the
metadata files unchanged. It reported all 32 missing PDFs and
completed without crashing.