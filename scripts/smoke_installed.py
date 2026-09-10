"""Run with the target venv's python -I; never add checkout sources to sys.path."""
from pathlib import Path
from tempfile import TemporaryDirectory
import importlib.metadata
import city_glimpse

module = Path(city_glimpse.__file__).resolve()
checkout = Path(__file__).resolve().parents[1]
assert not module.is_relative_to(checkout), f"Imported checkout source, not installed wheel: {module}"
with TemporaryDirectory(prefix="city-glimpse-smoke-") as temp:
    topic = Path(temp) / "topics.csv"
    topic.write_text("text_id,author,full_post_text,dominant_topic\na,u1,good park,42\n", encoding="utf-8")
    data = city_glimpse.load_city_data(topic)
    result = city_glimpse.search_smart_guide(data, topic_id=42, keyword="park")
    assert len(result) == 1 and result.iloc[0]["text_id"] == "a"
print(f"Installed wheel smoke passed: city-glimpse {importlib.metadata.version('city-glimpse')}")
