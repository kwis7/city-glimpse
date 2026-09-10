from pathlib import Path
import sys
import tempfile
import unittest

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT / "02_code"))

from city_glimpse import (
    build_reply_edges,
    load_city_data,
    search_smart_guide,
    summarize_business_targets,
)


def _write_fixture_csvs(tmp_path: Path) -> tuple[Path, Path]:
    topics = pd.DataFrame(
        [
            {
                "text_id": "t3_a",
                "author": "local_expert",
                "full_post_text": "Prairie Lights is a quiet downtown bookstore and cafe.",
                "dominant_topic": 7,
                "topic_contribution": 0.84,
                "timestamp": "2025-10-01T12:00:00+00:00",
                "interaction_type": "self_post",
                "target_id": "",
            },
            {
                "text_id": "t1_b",
                "author": "newcomer",
                "full_post_text": "The downtown cafe was fine, but it was crowded.",
                "dominant_topic": 7,
                "topic_contribution": 0.63,
                "timestamp": "2025-10-01T13:00:00+00:00",
                "interaction_type": "reply_to_post",
                "target_id": "t3_a",
            },
            {
                "text_id": "t1_c",
                "author": "[deleted]",
                "full_post_text": "Deleted users should not remain in the public-facing guide.",
                "dominant_topic": 3,
                "topic_contribution": 0.50,
                "timestamp": "2025-10-01T14:00:00+00:00",
                "interaction_type": "reply_to_post",
                "target_id": "t3_a",
            },
            {
                "text_id": "t3_d",
                "author": "event_fan",
                "full_post_text": "The farmers market is great for weekend events.",
                "dominant_topic": 3,
                "topic_contribution": 0.72,
                "timestamp": "2025-10-02T09:00:00+00:00",
                "interaction_type": "self_post",
                "target_id": "",
            },
        ]
    )
    locations = pd.DataFrame(
        [
            {"text_id": "t3_a", "locations": "['prairie lights', 'downtown']"},
            {"text_id": "t1_b", "locations": "['downtown']"},
            {"text_id": "t1_c", "locations": "[]"},
            {"text_id": "t3_d", "locations": "['farmers market']"},
        ]
    )

    topics_path = tmp_path / "topics.csv"
    locations_path = tmp_path / "locations.csv"
    topics.to_csv(topics_path, index=False)
    locations.to_csv(locations_path, index=False)
    return topics_path, locations_path


class InterfaceTests(unittest.TestCase):
    def test_load_city_data_merges_locations_and_sentiment(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            topics_path, locations_path = _write_fixture_csvs(Path(tmp))

            data = load_city_data(topics_path, locations_path)

            self.assertEqual(list(data["text_id"]), ["t3_a", "t1_b", "t3_d"])
            self.assertIn("location", data.columns)
            self.assertIn("sentiment_score", data.columns)
            self.assertEqual(
                data.loc[data["text_id"] == "t3_a", "location"].iloc[0],
                "['prairie lights', 'downtown']",
            )


    def test_search_smart_guide_filters_by_topic_keyword_and_rank(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            topics_path, locations_path = _write_fixture_csvs(Path(tmp))
            data = load_city_data(topics_path, locations_path)

            results = search_smart_guide(
                data,
                topic_id=7,
                keyword="downtown",
                rank_by="sentiment",
                limit=5,
            )

            self.assertEqual(list(results["text_id"]), ["t3_a", "t1_b"])
            self.assertEqual(results["match_scope"].iloc[0], "topic_keyword")
            self.assertGreaterEqual(
                results["topic_influence"].iloc[0],
                results["topic_influence"].iloc[1],
            )


    def test_search_smart_guide_falls_back_to_global_keyword(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            topics_path, locations_path = _write_fixture_csvs(Path(tmp))
            data = load_city_data(topics_path, locations_path)

            results = search_smart_guide(
                data,
                topic_id=7,
                keyword="farmers",
                rank_by="activity",
                limit=5,
            )

            self.assertEqual(list(results["text_id"]), ["t3_d"])
            self.assertEqual(results["match_scope"].iloc[0], "global_keyword_fallback")

    def test_search_smart_guide_treats_special_characters_as_literal_text(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            topics_path, locations_path = _write_fixture_csvs(Path(tmp))
            data = load_city_data(topics_path, locations_path)
            data.loc[data["text_id"] == "t3_a", "full_post_text"] = "A [quiet] downtown bookstore."

            results = search_smart_guide(data, keyword="[quiet]")

            self.assertEqual(len(results), 1)
            self.assertEqual(results.loc[0, "text_id"], "t3_a")

    def test_load_city_data_reports_missing_required_topic_columns(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            topics_path = Path(tmp) / "topics.csv"
            pd.DataFrame([{"text_id": "t1", "author": "reader"}]).to_csv(topics_path, index=False)

            with self.assertRaisesRegex(ValueError, "full_post_text"):
                load_city_data(topics_path)


    def test_summarize_business_targets_returns_activity_metrics(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            topics_path, locations_path = _write_fixture_csvs(Path(tmp))
            data = load_city_data(topics_path, locations_path)

            summary = summarize_business_targets(
                data,
                {"Prairie Lights": ["prairie lights"], "Farmers Market": ["farmers"]},
            )

            self.assertEqual(list(summary["business"]), ["Prairie Lights", "Farmers Market"])
            self.assertGreaterEqual(
                set(summary.columns),
                {
                    "business",
                    "total_mentions",
                    "primary_topic",
                    "avg_sentiment",
                    "most_active_author",
                },
            )

    def test_build_reply_edges_counts_user_interactions(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            topics_path, locations_path = _write_fixture_csvs(Path(tmp))
            data = load_city_data(topics_path, locations_path)

            edges = build_reply_edges(data)

            self.assertEqual(len(edges), 1)
            self.assertEqual(edges.iloc[0]["source"], "newcomer")
            self.assertEqual(edges.iloc[0]["target"], "local_expert")
            self.assertEqual(edges.iloc[0]["weight"], 1)

    def test_build_reply_edges_ignores_missing_authors_and_targets(self) -> None:
        data = pd.DataFrame(
            [
                {
                    "text_id": "root",
                    "author": "root_author",
                    "target_id": "",
                    "interaction_type": "self_post",
                },
                {
                    "text_id": "missing_author",
                    "author": pd.NA,
                    "target_id": "root",
                    "interaction_type": "reply_to_post",
                },
                {
                    "text_id": "missing_target",
                    "author": "reply_author",
                    "target_id": pd.NA,
                    "interaction_type": "reply_to_post",
                },
            ]
        )

        edges = build_reply_edges(data)

        self.assertTrue(edges.empty)


if __name__ == "__main__":
    unittest.main()
