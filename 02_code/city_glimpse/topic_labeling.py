"""Exploratory topic-label suggestions for city-conversation topic models."""

from __future__ import annotations

from collections import Counter
from collections.abc import Callable, Mapping
import re
from typing import Any

import pandas as pd


DEFAULT_STOP_WORDS = {
    "about",
    "after",
    "again",
    "against",
    "also",
    "among",
    "and",
    "another",
    "are",
    "around",
    "been",
    "because",
    "before",
    "being",
    "between",
    "could",
    "does",
    "doing",
    "down",
    "each",
    "else",
    "even",
    "ever",
    "every",
    "from",
    "for",
    "going",
    "had",
    "has",
    "have",
    "here",
    "into",
    "just",
    "like",
    "made",
    "make",
    "many",
    "might",
    "more",
    "near",
    "need",
    "only",
    "over",
    "people",
    "really",
    "same",
    "should",
    "some",
    "such",
    "than",
    "that",
    "the",
    "their",
    "them",
    "then",
    "there",
    "these",
    "they",
    "this",
    "those",
    "through",
    "was",
    "very",
    "want",
    "were",
    "what",
    "when",
    "where",
    "which",
    "while",
    "with",
    "without",
    "would",
    "your",
}


def extract_topic_evidence(
    data: pd.DataFrame,
    *,
    topic_column: str = "dominant_topic",
    text_column: str = "full_post_text",
    top_n_keywords: int = 8,
    examples_per_topic: int = 3,
    stop_words: set[str] | None = None,
) -> dict[int, dict[str, object]]:
    """Extract keywords and representative examples for each topic."""

    _require_columns(data, {topic_column, text_column})
    active_stop_words = DEFAULT_STOP_WORDS | {word.lower() for word in stop_words or set()}
    evidence: dict[int, dict[str, object]] = {}

    usable = data.dropna(subset=[topic_column, text_column]).copy()
    usable[topic_column] = usable[topic_column].astype(float).astype(int)

    for topic_id, group in usable.groupby(topic_column, sort=True):
        tokens = _tokenize_many(group[text_column], active_stop_words)
        keywords = [word for word, _count in Counter(tokens).most_common(top_n_keywords)]
        examples = _representative_examples(group, text_column, examples_per_topic)
        evidence[int(topic_id)] = {
            "topic_id": int(topic_id),
            "keywords": keywords,
            "representative_examples": examples,
            "document_count": int(len(group)),
        }

    return evidence


def suggest_topic_labels(
    data: pd.DataFrame,
    *,
    method: str = "keyword",
    topic_column: str = "dominant_topic",
    text_column: str = "full_post_text",
    top_n_keywords: int = 8,
    examples_per_topic: int = 3,
    stop_words: set[str] | None = None,
    llm_labeler: Callable[[dict[str, object]], str] | None = None,
    bertopic_model: Any | None = None,
) -> dict[int, dict[str, object]]:
    """Suggest exploratory labels for topic ids.

    The default keyword method is offline and dependency-light. The LLM and
    BERTopic paths are adapter hooks: pass a callable/model from your own
    environment when you want those optional strategies.
    """

    method_name = method.lower().strip()
    evidence = extract_topic_evidence(
        data,
        topic_column=topic_column,
        text_column=text_column,
        top_n_keywords=top_n_keywords,
        examples_per_topic=examples_per_topic,
        stop_words=stop_words,
    )

    if method_name == "llm" and llm_labeler is None:
        raise ValueError("method='llm' requires an llm_labeler callable.")
    if method_name == "bertopic" and bertopic_model is None:
        raise ValueError("method='bertopic' requires a bertopic_model object.")
    if method_name not in {"keyword", "llm", "bertopic"}:
        raise ValueError("method must be 'keyword', 'llm', or 'bertopic'.")

    suggestions: dict[int, dict[str, object]] = {}
    for topic_id, topic_evidence in evidence.items():
        if method_name == "keyword":
            suggested_label = _label_from_keywords(topic_evidence["keywords"])
        elif method_name == "llm":
            suggested_label = _clean_label(llm_labeler(topic_evidence))  # type: ignore[misc]
        else:
            suggested_label = _label_from_bertopic(
                bertopic_model,
                topic_id,
                topic_evidence["keywords"],
            )

        suggestions[topic_id] = {
            **topic_evidence,
            "suggested_label": suggested_label,
            "method": method_name,
            "needs_review": True,
        }

    return suggestions


def _require_columns(data: pd.DataFrame, required: set[str]) -> None:
    missing = required - set(data.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")


def _tokenize_many(texts: pd.Series, stop_words: set[str]) -> list[str]:
    tokens: list[str] = []
    for text in texts.fillna(""):
        for match in re.findall(r"[A-Za-z][A-Za-z'-]+", str(text).lower()):
            word = match.strip("'")
            if len(word) < 3 or word in stop_words:
                continue
            tokens.append(word)
    return tokens


def _representative_examples(
    group: pd.DataFrame,
    text_column: str,
    examples_per_topic: int,
) -> list[str]:
    if "topic_contribution" in group.columns:
        ranked = group.sort_values("topic_contribution", ascending=False)
    else:
        ranked = group

    examples: list[str] = []
    for text in ranked[text_column].dropna().astype(str):
        normalized = " ".join(text.split())
        examples.append(normalized[:240])
        if len(examples) >= examples_per_topic:
            break
    return examples


def _label_from_keywords(keywords: object) -> str:
    words = [str(word) for word in keywords if str(word).strip()]  # type: ignore[union-attr]
    if not words:
        return "Unlabeled Topic"
    return " / ".join(word.title() for word in words[:3])


def _label_from_bertopic(
    bertopic_model: Any,
    topic_id: int,
    fallback_keywords: object,
) -> str:
    if hasattr(bertopic_model, "get_topic"):
        terms = bertopic_model.get_topic(topic_id)
        if terms:
            keywords = [term for term, _score in terms if term]
            return _label_from_keywords(keywords)

    if hasattr(bertopic_model, "generate_topic_labels"):
        generated = bertopic_model.generate_topic_labels()
        if isinstance(generated, Mapping):
            label = generated.get(topic_id)
        else:
            label = generated[topic_id] if topic_id < len(generated) else None
        if label:
            return _clean_label(str(label))

    return _label_from_keywords(fallback_keywords)


def _clean_label(label: str) -> str:
    cleaned = " ".join(str(label).split())
    if not cleaned:
        raise ValueError("Topic labeler returned an empty label.")
    return cleaned
