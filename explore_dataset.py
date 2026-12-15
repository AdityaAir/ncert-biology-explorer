import pymupdf
import json
from pathlib import Path
from collections import Counter
import argparse

parser = argparse.ArgumentParser()
parser.add_argument("--pdf-dir", type=Path, required=True)
parser.add_argument("--manifest", type=Path, required=True)
parser.add_argument("--pages", type=Path, required=True)
args = parser.parse_args()

# Read chapter details
with open(args.manifest, encoding="utf-8") as f:
    manifest = json.load(f)

print("Dataset version:", manifest["corpus_version"])

pdf_count = {11: 0, 12: 0}
page_count = {11: 0, 12: 0}

expected = set()
page_ids = []
positions = []
errors = []

# Check each PDF
for doc in manifest["documents"]:
    cls = doc["class"]
    doc_id = doc["document_id"]
    count = doc["physical_page_count"]

    path = args.pdf_dir / Path(doc["relative_path"]).relative_to("NCERT_RAG_DATA")

    for i in range(1, count + 1):
        expected.add((doc_id, i))

    if not path.is_file():
        errors.append(f"Missing PDF: {path.name}")
        continue

    try:
        with pymupdf.open(path) as pdf:
            actual = len(pdf)

        pdf_count[cls] += 1
        page_count[cls] += actual

        if actual != count:
            errors.append(f"{path.name}: expected {count}, found {actual}")

    except Exception as e:
        errors.append(f"Cannot open {path.name}: {e}")

# Read Page IDs
with open(args.pages, encoding="utf-8") as f:
    for line in f:
        if line.strip():
            page = json.loads(line)
            page_ids.append(page["page_id"])
            positions.append(
                (page["document_id"], page["physical_page_number"])
            )

# Find missing and duplicate entries
missing = expected - set(positions)
extra = set(positions) - expected

duplicate_ids = [
    key for key, value in Counter(page_ids).items() if value > 1
]

duplicate_positions = [
    key for key, value in Counter(positions).items() if value > 1
]

# Display results
for cls in [11, 12]:
    print(f"Class {cls}: {pdf_count[cls]} PDFs, {page_count[cls]} pages")

print("Total PDFs:", sum(pdf_count.values()))
print("Total pages:", sum(page_count.values()))
print("Unique Page IDs:", len(set(page_ids)))

print("Missing positions:", sorted(missing))
print("Unexpected positions:", sorted(extra))
print("Duplicate IDs:", duplicate_ids)
print("Duplicate positions:", duplicate_positions)

if errors:
    for error in errors:
        print(error)
else:
    print("All PDF page counts match the manifest.")