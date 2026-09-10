from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[2]
CODE_DIR = PROJECT_ROOT / "02_code"
sys.path.insert(0, str(CODE_DIR))

from city_glimpse import (  # noqa: E402
    build_reply_edges,
    load_city_data,
    search_smart_guide,
    suggest_topic_labels,
    summarize_business_targets,
)


SAMPLE_DIR = PROJECT_ROOT / "03_sample_data" / "sample"


def main() -> None:
    data = load_city_data(
        SAMPLE_DIR / "starting_data_with_topics.csv",
        SAMPLE_DIR / "location_annotations.csv",
    )

    print("Smart Guide results")
    print(search_smart_guide(data, topic_id=7, keyword="downtown")[["author", "location", "full_post_text"]])

    print("\nBusiness/location summary")
    targets = {
        "Prairie Lights": ["prairie lights"],
        "Hy-Vee": ["hy-vee", "hyvee"],
        "Deadwood": ["deadwood"],
    }
    print(summarize_business_targets(data, targets))

    print("\nExploratory topic label suggestions")
    labels = suggest_topic_labels(data, method="keyword", top_n_keywords=5)
    for topic_id, topic_info in labels.items():
        print(f"{topic_id}: {topic_info['suggested_label']} | review={topic_info['needs_review']}")

    print("\nReply edges")
    print(build_reply_edges(data))


if __name__ == "__main__":
    main()
