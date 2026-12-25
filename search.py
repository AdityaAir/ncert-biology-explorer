import json
import argparse
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

parser = argparse.ArgumentParser()
parser.add_argument("--passages", required=True)
parser.add_argument("--questions", required=True)
parser.add_argument("--output", required=True)
parser.add_argument("--k", type=int, default=3)
args = parser.parse_args()

if args.k < 1:
    parser.error("K must be positive")


def read_file(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


passages = read_file(args.passages)
questions = read_file(args.questions)

texts = [p["text"] for p in passages]

# Build the TF-IDF index
vectorizer = TfidfVectorizer(stop_words="english")
matrix = vectorizer.fit_transform(texts)

print("Passages indexed:", len(passages))


def search(question, k):
    query = vectorizer.transform([question])
    scores = cosine_similarity(query, matrix)[0]

    indices = sorted(
        range(len(scores)),
        key=lambda i: (-scores[i], passages[i]["passage_id"])
    )

    results = []
    seen = set()

    for i in indices:
        if scores[i] <= 0:
            break

        p = passages[i]

        if p["passage_id"] in seen:
            continue

        seen.add(p["passage_id"])
        results.append((p, scores[i]))

        if len(results) == k:
            break

    return results


with open(args.output, "w", encoding="utf-8") as out:
    for q in questions:
        print("\nQuestion:", q["question"])

        results = search(q["question"], args.k)
        ids = []

        if not results:
            print("No matching passages found.")

        for rank, (p, score) in enumerate(results, 1):
            ids.append(p["passage_id"])

            print("\nRank:", rank)
            print("Score:", round(float(score), 6))
            print("Passage ID:", p["passage_id"])
            print("Document ID:", p["document_id"])
            print("Page IDs:", p["source_page_ids"])
            print("Preview:", p["text"][:150])

        record = {
            "question_id": q["question_id"],
            "passage_ids": ids
        }

        out.write(json.dumps(record) + "\n")