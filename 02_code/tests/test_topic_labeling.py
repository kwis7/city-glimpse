from pathlib import Path
import sys
import unittest

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT / "02_code"))

from city_glimpse import suggest_topic_labels


def _topic_rows() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "text_id": "a",
                "author": "newcomer",
                "full_post_text": "Moving to Chicago and comparing Logan Square apartments near the Blue Line.",
                "dominant_topic": 9,
                "topic_contribution": 0.91,
            },
            {
                "text_id": "b",
                "author": "local",
                "full_post_text": "Logan Square is good for transit, cafes, and apartment hunting.",
                "dominant_topic": 9,
                "topic_contribution": 0.82,
            },
            {
                "text_id": "c",
                "author": "foodie",
                "full_post_text": "Best Chicago pizza includes Pequod and Lou Malnati for visitors.",
                "dominant_topic": 7,
                "topic_contribution": 0.88,
            },
            {
                "text_id": "d",
                "author": "foodie2",
                "full_post_text": "People recommend tavern style pizza around Lincoln Square.",
                "dominant_topic": 7,
                "topic_contribution": 0.79,
            },
        ]
    )


class TopicLabelingTests(unittest.TestCase):
    def test_keyword_method_suggests_labels_with_review_metadata(self) -> None:
        labels = suggest_topic_labels(_topic_rows(), method="keyword", top_n_keywords=4)

        self.assertEqual(set(labels), {7, 9})
        self.assertIn("pizza", labels[7]["suggested_label"].lower())
        self.assertIn("logan", labels[9]["suggested_label"].lower())
        self.assertEqual(labels[7]["method"], "keyword")
        self.assertTrue(labels[7]["needs_review"])
        self.assertLessEqual(len(labels[7]["keywords"]), 4)
        self.assertGreaterEqual(len(labels[7]["representative_examples"]), 1)

    def test_keyword_method_filters_common_stop_words_from_labels(self) -> None:
        data = pd.DataFrame(
            [
                {
                    "full_post_text": "Downtown and downtown and downtown was quiet for studying.",
                    "dominant_topic": 7,
                },
                {
                    "full_post_text": "Coffee and cafes were good for newcomers.",
                    "dominant_topic": 7,
                },
            ]
        )

        labels = suggest_topic_labels(data, method="keyword", top_n_keywords=6)

        keywords = set(labels[7]["keywords"])
        self.assertNotIn("and", keywords)
        self.assertNotIn("for", keywords)
        self.assertNotIn("was", keywords)
        self.assertNotIn("were", keywords)

    def test_llm_method_uses_supplied_callable_without_api_dependency(self) -> None:
        def fake_labeler(evidence: dict[str, object]) -> str:
            return f"Local label from {evidence['keywords'][0]}"

        labels = suggest_topic_labels(
            _topic_rows(),
            method="llm",
            llm_labeler=fake_labeler,
            top_n_keywords=3,
        )

        self.assertEqual(labels[7]["method"], "llm")
        self.assertEqual(labels[7]["suggested_label"], "Local label from pizza")
        self.assertTrue(labels[7]["needs_review"])

    def test_bertopic_method_requires_model_object(self) -> None:
        with self.assertRaisesRegex(ValueError, "bertopic_model"):
            suggest_topic_labels(_topic_rows(), method="bertopic")


if __name__ == "__main__":
    unittest.main()
