"""Fetch the screener table once and write data/snapshot.csv + meta.

Run by .github/workflows/refresh-snapshot.yml on a weekday schedule;
the workflow force-pushes the two files to the orphan data-snapshot
branch. Exits non-zero if both Yahoo and TradingView fail, leaving
the previous snapshot in place.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))

from data import load_live_table, save_snapshot  # noqa: E402

if __name__ == "__main__":
    result = load_live_table()
    meta = save_snapshot(result)
    print(f"snapshot: {meta['rows']} rows, source={meta['source']}, "
          f"enriched={meta['enriched']}, at {meta['fetched_at']}")
