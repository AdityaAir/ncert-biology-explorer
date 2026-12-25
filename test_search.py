import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class SearchTests(unittest.TestCase):

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name)

        self.passages = [
            {"passage_id": "p2", "document_id": "d1",
             "source_page_ids": ["page2"],
             "text": "chlorophyll sunlight photosynthesis"},
            {"passage_id": "p1", "document_id": "d1",
             "source_page_ids": ["page1"],
             "text": "chlorophyll sunlight photosynthesis"},
            {"passage_id": "p3", "document_id": "d2",
             "source_page_ids": ["page3"],
             "text": "heart blood circulation"}
        ]

    def run_search(self, question, k=10):
        passages = self.folder / "passages.jsonl"
        questions = self.folder / "questions.jsonl"
        output = self.folder / "results.jsonl"

        passages.write_text(
            "".join(json.dumps(p) + "\n" for p in self.passages),
            encoding="utf-8"
        )

        questions.write_text(
            json.dumps({"question_id": "q1", "question": question}) + "\n",
            encoding="utf-8"
        )

        subprocess.run([
            sys.executable, str(Path(__file__).with_name("search.py")),
            "--passages", str(passages),
            "--questions", str(questions),
            "--output", str(output),
            "--k", str(k)
        ], check=True, capture_output=True, text=True)

        result = json.loads(output.read_text(encoding="utf-8"))
        self.assertEqual(result["question_id"], "q1")
        return result["passage_ids"]

    def test_relevant_passage(self):
        self.assertEqual(self.run_search("blood circulation"), ["p3"])

    def test_unknown_word(self):
        self.assertEqual(self.run_search("xyzqwertyplmokn"), [])

    def test_tie_breaking(self):
        self.assertEqual(self.run_search("chlorophyll"), ["p1", "p2"])

    def test_top_k_limit(self):
        self.assertEqual(self.run_search("sunlight", 1), ["p1"])

    def test_duplicate_ids(self):
        self.passages.append(self.passages[0].copy())
        self.assertEqual(self.run_search("photosynthesis"), ["p1", "p2"])

    def test_empty_question(self):
        self.assertEqual(self.run_search(""), [])

    def test_invalid_k(self):
        with self.assertRaises(subprocess.CalledProcessError) as error:
            self.run_search("blood", 0)
        self.assertIn("K must be positive", error.exception.stderr)


if __name__ == "__main__":
    unittest.main()
