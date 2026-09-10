"""Callable interfaces for city-conversation topic, location, and network analysis."""

from __future__ import annotations

import ast
import math
import re
from numbers import Integral
from collections import defaultdict
from pathlib import Path
from typing import Mapping, Sequence

import pandas as pd


TOPIC_NAMES: dict[int, str] = {
    0: "Local Politics & Voting",
    1: "Community Life & Work",
    2: "Crime & Incidents",
    3: "Local Events & Meetups",
    4: "Social Issues & Rights",
    5: "Nostalgia & City History",
    6: "Policing, Rants & Controversies",
    7: "Food & Recommendations",
    8: "Traffic Complaints & Rants",
    9: "Newcomers & Moving",
    10: "Housing & Services Help",
}


POSITIVE_WORDS = {
    "awesome",
    "best",
    "calm",
    "clean",
    "cool",
    "easy",
    "excellent",
    "favorite",
    "fine",
    "friendly",
    "good",
    "great",
    "helpful",
    "love",
    "nice",
    "quiet",
    "recommend",
}

NEGATIVE_WORDS = {
    "bad",
    "busy",
    "complaint",
    "crowded",
    "difficult",
    "hate",
    "issue",
    "loud",
    "problem",
    "rough",
    "terrible",
    "worst",
}


def load_city_data(
    topics_path: str | Path,
    locations_path: str | Path | None = None,
    *,
    drop_deleted_authors: bool = True,
) -> pd.DataFrame:
    """Load topic-level data and optionally merge location annotations."""

    topics = pd.read_csv(topics_path, dtype=str, keep_default_na=False)
    data = topics.copy()
    _require_columns(data, {"text_id", "author", "full_post_text", "dominant_topic"})

    for column in ("text_id", "author", "full_post_text", "dominant_topic"):
        if data[column].map(_is_blank).any():
            raise ValueError(f"{column} must be nonempty.")
    data["text_id"] = data["text_id"].str.strip()
    data["author"] = data["author"].str.strip()
    if data["text_id"].duplicated().any():
        raise ValueError("Duplicate text_id in conversation data.")
    data["dominant_topic"] = data["dominant_topic"].map(_normalize_topic)
    if "location" not in data.columns:
        data["location"] = ""
    if "locations" in data.columns:
        data["location"] = data["location"].where(~data["location"].map(_is_blank), data["locations"])
    if "topic_contribution" in data.columns:
        data["topic_contribution"] = data["topic_contribution"].map(
            lambda value: 0.0 if _is_blank(value) else _validate_contribution(value)
        )

    if locations_path is not None:
        locations = pd.read_csv(locations_path, dtype=str, keep_default_na=False)
        if "locations" in locations.columns and "location" not in locations.columns:
            locations = locations.rename(columns={"locations": "location"})

        merge_cols = [col for col in ["text_id", "location"] if col in locations.columns]
        if set(merge_cols) != {"text_id", "location"}:
            raise ValueError("locations_path must include text_id and location/locations columns.")
        locations["text_id"] = locations["text_id"].str.strip()
        if locations["text_id"].map(_is_blank).any():
            raise ValueError("Annotation text_id must be nonempty.")
        if locations["text_id"].duplicated().any():
            raise ValueError("Duplicate text_id in location annotations.")
        annotations = locations.set_index("text_id")["location"]
        override = data["text_id"].map(annotations)
        data["location"] = override.where(~override.map(_is_blank), data["location"])

    if "location" not in data.columns:
        data["location"] = pd.NA

    if drop_deleted_authors and "author" in data.columns:
        data = data[data["author"] != "[deleted]"].copy()

    if "sentiment_score" not in data.columns:
        data["sentiment_score"] = ""
    data["sentiment_score"] = [
        _score_sentiment(text) if _is_blank(score) else _validate_sentiment(score)
        for text, score in zip(data["full_post_text"], data["sentiment_score"])
    ]

    return data.reset_index(drop=True)


def search_smart_guide(
    data: pd.DataFrame,
    *,
    topic_id: int | None = None,
    keyword: str | None = None,
    rank_by: str = "sentiment",
    limit: int = 10,
) -> pd.DataFrame:
    """Search subreddit records by topic and/or keyword, then rank the matches."""

    if rank_by not in {"sentiment", "activity"}:
        raise ValueError("rank_by must be 'sentiment' or 'activity'.")

    if isinstance(limit, bool) or not isinstance(limit, Integral) or limit <= 0:
        raise ValueError("limit must be a positive integer.")
    topic_id = _normalize_topic(topic_id, allow_empty=True)
    results = data.copy()
    results["topic_influence"] = _topic_influence(results, topic_id)

    query = keyword.strip() if keyword else None
    match_scope = "global_feed"

    if topic_id is not None and query:
        topic_filtered = _filter_topic(results, topic_id)
        filtered = _filter_keyword(topic_filtered, query)
        if filtered.empty:
            results = _filter_keyword(results, query)
            match_scope = "global_keyword_fallback"
        else:
            results = filtered
            match_scope = "topic_keyword"
    elif topic_id is not None:
        results = _filter_topic(results, topic_id)
        match_scope = "topic"
    elif query:
        results = _filter_keyword(results, query)
        match_scope = "keyword"

    if rank_by == "sentiment":
        sort_cols = ["sentiment_score", "topic_influence"]
    else:
        sort_cols = ["topic_influence", "sentiment_score"]

    ranked = (
        results.sort_values(sort_cols + ["text_id"], ascending=[False, False, True], kind="stable")
        .drop_duplicates(subset=["full_post_text"], keep="first")
        .head(limit)
        .copy()
    )
    ranked["match_scope"] = match_scope
    return ranked.reset_index(drop=True)


def summarize_business_targets(
    data: pd.DataFrame,
    targets: Mapping[str, Sequence[str]],
    *,
    topic_names: Mapping[int, str] | None = None,
) -> pd.DataFrame:
    """Summarize mentions, sentiment, primary topic, and active users for targets."""

    labels = topic_names or TOPIC_NAMES
    rows: list[dict[str, object]] = []

    for name, keywords in targets.items():
        subset = _filter_any_keyword(data, keywords)
        if subset.empty:
            continue

        top_topics = subset["dominant_topic"].value_counts()
        primary_topic_id = int(top_topics.index[0])
        primary_topic_name = labels.get(primary_topic_id, f"Topic {primary_topic_id}")
        top_author_counts = subset["author"].value_counts()
        top_author = str(top_author_counts.index[0])
        top_author_mentions = int(top_author_counts.iloc[0])

        rows.append(
            {
                "business": name,
                "total_mentions": int(len(subset)),
                "primary_topic": f"{primary_topic_id}: {primary_topic_name}",
                "avg_sentiment": round(float(subset["sentiment_score"].mean()), 3),
                "most_active_author": f"{top_author} ({top_author_mentions} interactions)",
            }
        )

    return pd.DataFrame(rows)


def build_reply_edges(data: pd.DataFrame) -> pd.DataFrame:
    """Build weighted user-to-user reply edges from flattened subreddit records."""

    required = {"text_id", "author", "target_id", "interaction_type"}
    missing = required - set(data.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")

    id_to_author = {
        text_id: author
        for text_id, author in (
            (_clean_node_value(row.text_id), _clean_node_value(row.author))
            for row in data[["text_id", "author"]].itertuples(index=False)
        )
        if text_id is not None and author is not None
    }
    edges: defaultdict[tuple[str, str], int] = defaultdict(int)

    replies = data[data["interaction_type"].isin(["reply_to_post", "reply_to_comment"])]
    for row in replies.itertuples(index=False):
        source = _clean_node_value(getattr(row, "author"))
        target_id = _clean_node_value(getattr(row, "target_id"))
        if source is None or target_id is None:
            continue
        target = id_to_author.get(target_id)
        if target is not None and source != target:
            edges[(source, target)] += 1

    return pd.DataFrame(
        [
            {"source": source, "target": target, "weight": weight}
            for (source, target), weight in sorted(edges.items())
        ],
        columns=["source", "target", "weight"],
    )


def clean_location_string(location_value: object) -> str:
    """Convert raw location list strings into readable labels."""

    if pd.isna(location_value):
        return "General Discussion"

    location_text = str(location_value)
    try:
        if location_text.startswith("[") and location_text.endswith("]"):
            parsed = ast.literal_eval(location_text)
            if isinstance(parsed, list):
                clean_items = [str(item) for item in parsed if item]
                return ", ".join(clean_items) if clean_items else "General Discussion"
    except (SyntaxError, ValueError):
        pass

    return location_text.replace("'", "").replace('"', "")


def _score_sentiment(text: str) -> float:
    words = set(re.findall(r"[a-z]+", str(text).lower()))
    positive = len(words & POSITIVE_WORDS)
    negative = len(words & NEGATIVE_WORDS)
    if positive == 0 and negative == 0:
        return 0.0
    return (positive - negative) / (positive + negative)


def _topic_influence(data: pd.DataFrame, topic_id: int | None) -> pd.Series:
    if topic_id is None:
        counts = data["author"].value_counts()
    else:
        topic_data = _filter_topic(data, topic_id)
        counts = topic_data["author"].value_counts()
    return data["author"].map(counts).fillna(0).astype(int)


def _filter_topic(data: pd.DataFrame, topic_id: int) -> pd.DataFrame:
    return data[data["dominant_topic"] == topic_id]


def _filter_keyword(data: pd.DataFrame, keyword: str) -> pd.DataFrame:
    query = keyword.strip()
    location_mask = data["location"].astype(str).str.contains(query, case=False, na=False, regex=False)
    text_mask = data["full_post_text"].astype(str).str.contains(query, case=False, na=False, regex=False)
    return data[location_mask | text_mask]


def _filter_any_keyword(data: pd.DataFrame, keywords: Sequence[str]) -> pd.DataFrame:
    mask = pd.Series(False, index=data.index)
    for keyword in keywords:
        query = keyword.strip()
        if not query:
            continue
        location_mask = data["location"].astype(str).str.contains(query, case=False, na=False, regex=False)
        text_mask = data["full_post_text"].astype(str).str.contains(query, case=False, na=False, regex=False)
        mask = mask | location_mask | text_mask
    return data[mask]


def _clean_node_value(value: object) -> str | None:
    if pd.isna(value):
        return None
    text = str(value).strip()
    if not text or text in {"nan", "None", "[deleted]"}:
        return None
    return text


def _require_columns(data: pd.DataFrame, required: set[str]) -> None:
    missing = required - set(data.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")


def _is_blank(value: object) -> bool:
    return pd.isna(value) or not str(value).strip()


def _normalize_topic(value: object, *, allow_empty: bool = False) -> int | None:
    if allow_empty and (_is_blank(value) or str(value).strip().lower() == "all"):
        return None
    if isinstance(value, bool) or _is_blank(value):
        raise ValueError("dominant_topic/topic_id must be an integer >= 0.")
    try:
        number = float(value)
    except (ValueError, TypeError):
        raise ValueError("dominant_topic/topic_id must be an integer >= 0.") from None
    if not math.isfinite(number) or number < 0 or not number.is_integer():
        raise ValueError("dominant_topic/topic_id must be an integer >= 0.")
    return int(number)


def _validate_sentiment(value: object) -> float:
    try:
        number = float(value)
    except (ValueError, TypeError):
        raise ValueError("sentiment_score must be finite and in [-1, 1].") from None
    if not math.isfinite(number) or not -1 <= number <= 1:
        raise ValueError("sentiment_score must be finite and in [-1, 1].")
    return number


def _validate_contribution(value: object) -> float:
    try:
        number = float(value)
    except (ValueError, TypeError):
        raise ValueError("topic_contribution must be finite and in [0, 1].") from None
    if not math.isfinite(number) or not 0 <= number <= 1:
        raise ValueError("topic_contribution must be finite and in [0, 1].")
    return number
