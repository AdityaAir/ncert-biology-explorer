import json
import re
import argparse
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("--input", type=Path, required=True)
parser.add_argument("--output", type=Path, required=True)
args = parser.parse_args()


def clean_text(text):
    # Remove reprint notice from the end
    text = re.sub(
        r"(?im)^Reprint\s+\d{4}[-–]\d{2,4}\s*\Z",
        "",
        text
    )

    # Combine section numbers with their headings
    text = re.sub(
        r"(?m)^(\d+(?:\.\d+)+)[ \t]*\n(?=[A-Z])",
        r"\1 ",
        text
    )

    # Join lines that continue a sentence
    text = re.sub(
        r"(?<=[a-z,])\n(?=[a-z])",
        " ",
        text
    )

    return text.strip()


if args.input.resolve() == args.output.resolve():
    raise ValueError("Choose a separate output file.")

count = 0
changed = 0

args.output.parent.mkdir(parents=True, exist_ok=True)

with args.input.open(encoding="utf-8") as f, \
        args.output.open("w", encoding="utf-8") as out:

    for line in f:
        if not line.strip():
            continue

        passage = json.loads(line)
        original = passage["text"]
        cleaned = clean_text(original)

        if cleaned and cleaned != original:
            passage["text"] = cleaned
            changed += 1

        out.write(json.dumps(passage, ensure_ascii=False) + "\n")
        count += 1

print("Total passages:", count)
print("Passages modified:", changed)
print("Output:", args.output)