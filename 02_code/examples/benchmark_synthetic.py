"""Reproducible synthetic workload; timings measure this machine, not a SLA.

Run: python 02_code/examples/benchmark_synthetic.py --rows 10000 --repeats 5
"""
from __future__ import annotations
import argparse
import hashlib
import importlib.metadata
import json
from pathlib import Path
import platform
import statistics
import sys
import tempfile
import time
import pandas as pd

# Prefer the installed package; source checkout is a convenience fallback.
try:
    from city_glimpse import load_city_data, search_smart_guide
except ModuleNotFoundError:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from city_glimpse import load_city_data, search_smart_guide


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rows', type=int, default=10000)
    parser.add_argument('--repeats', type=int, default=5)
    args = parser.parse_args()
    if args.rows <= 0 or args.repeats <= 0:
        parser.error('rows and repeats must be positive')
    rows = [dict(text_id=f'r{i:09d}',author=f'user{i % 200}',
                 full_post_text=f"{'great' if i % 2 else 'bad'} cafe record {i}",
                 dominant_topic=i % 11,location=f'district {i % 20}') for i in range(args.rows)]
    loads, searches = [], []
    expected = None
    with tempfile.TemporaryDirectory() as tmp:
        csv = Path(tmp) / 'synthetic.csv'
        pd.DataFrame(rows).to_csv(csv,index=False)
        for _ in range(args.repeats):
            started=time.perf_counter(); data=load_city_data(csv); loads.append(time.perf_counter()-started)
            started=time.perf_counter(); result=search_smart_guide(data,topic_id=7,keyword='cafe',limit=10); searches.append(time.perf_counter()-started)
            ids=result.text_id.tolist()
            if expected is None: expected=ids
            assert ids == expected, 'nondeterministic result ordering'
    import city_glimpse.interface as interface_module
    try:
        distribution_version = importlib.metadata.version('city-glimpse')
    except importlib.metadata.PackageNotFoundError:
        distribution_version = None
    fingerprint = hashlib.sha256(Path(interface_module.__file__).read_bytes()).hexdigest()
    print(json.dumps(dict(dataset='deterministic synthetic; no external data',rows=args.rows,repeats=args.repeats,
                         python=platform.python_version(),python_implementation=platform.python_implementation(),pandas=pd.__version__,
                         os=platform.system(),os_release=platform.release(),machine=platform.machine(),processor=platform.processor(),
                         distribution_version=distribution_version,interface_sha256=fingerprint,
                         query=dict(topic_id=7,keyword='cafe',rank_by='sentiment',limit=10),
                         load_seconds_median=statistics.median(loads),search_seconds_median=statistics.median(searches),result_ids=expected),indent=2))

if __name__ == '__main__': main()
