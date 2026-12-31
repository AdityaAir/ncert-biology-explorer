import argparse
import json

from sentence_transformers import SentenceTransformer


def read_file(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


class DenseRetriever:
    def __init__(self, passages):
        self.passages = passages
        self.model = SentenceTransformer(
            "sentence-transformers/all-MiniLM-L6-v2",
            device="cpu"
        )

        texts = [p["text"] for p in passages]

        self.embeddings = self.model.encode(
            texts,
            batch_size=32,
            normalize_embeddings=True,
            show_progress_bar=True
        )

    def search(self, question, k=10):
        if not question.strip():
            return []

        query = self.model.encode(
            question,
            normalize_embeddings=True
        )

        scores = self.embeddings @ query

        indices = sorted(
            range(len(scores)),
            key=lambda i: (-scores[i], self.passages[i]["passage_id"])
        )

        results = []
        seen = set()

        for i in indices:
            passage_id = self.passages[i]["passage_id"]

            if passage_id in seen:
                continue

            seen.add(passage_id)
            results.append((self.passages[i], float(scores[i])))

            if len(results) == k:
                break

        return results


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--passages", required=True)
    parser.add_argument("--questions", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--k", type=int, default=10)
    args = parser.parse_args()

    if not 1 <= args.k <= 10:
        parser.error("K must be between 1 and 10")

    passages = read_file(args.passages)
    questions = read_file(args.questions)

    retriever = DenseRetriever(passages)

    print("Passages indexed:", len(passages))

    with open(args.output, "w", encoding="utf-8") as out:
        for q in questions:
            results = retriever.search(q["question"], args.k)

            record = {
                "question_id": q["question_id"],
                "passage_ids": [
                    p["passage_id"] for p, score in results
                ]
            }

            out.write(json.dumps(record) + "\n")

    print("Questions processed:", len(questions))
    print("Results saved to:", args.output)


if __name__ == "__main__":
    main()
