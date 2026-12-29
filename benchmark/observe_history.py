"""Optional isolated historical replay. Never use private data or start a server."""
from io import StringIO
import json
from pathlib import Path
import sys

import httpx
import pandas as pd


def sample():
    return pd.DatetimeIndex([pd.NaT, "2022-05-02", "2022-05-02"])


def batches(skipped):
    raw = "value\n" + "".join(f"{i}\n" for i in range(16))
    with pd.read_csv(StringIO(raw), engine="python", skiprows=skipped, chunksize=2) as reader:
        return [batch.value.tolist() for batch in reader]


index = sample()
_ = index.is_monotonic_increasing
headers = httpx.Headers({"X-Other": "yes"})
headers.update([("X-Item", "first"), ("X-Item", "second")])
facts = {
    "cache": [bool(sample().is_unique), bool(index.is_unique)],
    "headers": headers.get_list("x-item"),
    "chunks": batches([6]),
    "comparison": batches([1, 4, 5, 8]),
}
if len(sys.argv) == 2:
    for key, value in facts.items():
        (Path(sys.argv[1]) / f"{key}.json").write_text(json.dumps(value), encoding="utf-8")
    print("{}")
else:
    print(json.dumps(facts))
