import unittest

from dense_search import DenseRetriever


class TestDenseSearch(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        passages = [
            {
                "passage_id": "p1",
                "text": "Photosynthesis allows plants to produce food using sunlight."
            },
            {
                "passage_id": "p2",
                "text": "The human heart pumps blood throughout the body."
            },
            {
                "passage_id": "p3",
                "text": "DNA stores genetic information in living organisms."
            }
        ]

        cls.retriever = DenseRetriever(passages)

    def test_normal_search(self):
        results = self.retriever.search(
            "How do plants make food using sunlight?"
        )
        self.assertEqual(results[0][0]["passage_id"], "p1")

    def test_empty_query(self):
        self.assertEqual(self.retriever.search(""), [])

    def test_whitespace_query(self):
        self.assertEqual(self.retriever.search("   "), [])

    def test_top_k(self):
        results = self.retriever.search("genetic information", 2)
        self.assertEqual(len(results), 2)

    def test_distinct_results(self):
        results = self.retriever.search("biology")
        ids = [p["passage_id"] for p, score in results]
        self.assertEqual(len(ids), len(set(ids)))

    def test_score_order(self):
        results = self.retriever.search("human heart")
        scores = [score for p, score in results]
        self.assertEqual(scores, sorted(scores, reverse=True))


if __name__ == "__main__":
    unittest.main()
