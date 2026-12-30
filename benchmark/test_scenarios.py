"""Exercise generated rules without model or case definitions."""

import json
import subprocess
import sys
import tempfile
from pathlib import Path

entry = Path(sys.argv[1]).resolve() / "scripts/ready.py"
quote = "Independent hand calculations from the user"
examples = {
    "charge": [(3, 30)],
    "threshold": [(4, True), (5, False)],
    "chars": [("é ", 2)],
    "literal": [(" 001 ", " 001 "), ("001", "001"), ("x\r\n", "x\r\n")],
    "order": [([2, 10, 2], [2, 2, 10])],
    "sum": [([3, 3, -1], 5)],
    "search": [
        ({"text": "éaaa", "needle": "aa"}, [1]),
        ({"text": "abab", "needle": "ab"}, [0, 2]),
    ],
    "count": [
        ({"text": "aaa A", "needle": "a"}, 3),
        ({"text": "aaa", "needle": "aa"}, 1),
    ],
}
rules = {
    name: {"anchors": [(x, y, "public.txt", quote) for x, y in rows], "budget": 8}
    for name, rows in examples.items()
}
adapter = """
def observe(name,x):
    if name=="charge": return 10*x
    if name=="threshold": return x<=4
    if name=="chars": return len(x)
    if name=="literal": return x
    if name=="order": return sorted(x)
    if name=="sum": return sum(x)
    if name=="count": return x["text"].count(x["needle"])
    out=[]
    start=0
    while (i:=x["text"].find(x["needle"],start))!=-1:
        out.append(i)
        start=i+len(x["needle"])
    return out
"""


def invoke(flag, filename, expected=0):
    p = subprocess.run(
        [sys.executable, "-B", entry, "intent", "adapter.py", flag, filename],
        cwd=root,
        timeout=30,
        capture_output=True,
        check=False,
    )
    assert p.returncode == expected, (p.stderr[-500:], p.stdout[:300])
    return json.loads(p.stdout) if p.stdout else {}


with tempfile.TemporaryDirectory() as folder:
    root = Path(folder)
    (root / "public.txt").write_text(quote)
    path = root / "adapter.py"
    path.write_text("RULES=" + repr(rules) + adapter, encoding="utf8")
    result = invoke("--freeze", "a.json")
    for r in result["decisions"]:
        assert not r["gaps"], (r["rule"], r["survivors"], r["gaps"])
        assert 2 <= len(r["probes"]) <= min(8, r["generated"])
        assert {p["kind"] for p in r["probes"]} == {"control", "challenge"}
    assert invoke("--seal", "a.json")["status"] == "PASSED"
    path.write_text(
        "RULES=" + repr(rules) + adapter.replace("return 10*x", "return 10*min(x,3)"),
        encoding="utf8",
    )
    invoke("--freeze", "b.json")
    error = invoke("--seal", "b.json", 1)
    assert {v["rule"] for v in error["violations"]} == {"charge"}
    path.write_text(
        "RULES="
        + repr({"chars": {"anchors": [("ab", 2, "public.txt", quote)], "budget": 3}})
        + adapter
    )
    unsure = invoke("--freeze", "c.json")["decisions"][0]
    assert unsure["evidence_needed"] is not None and len(unsure["probes"]) == 3
    assert invoke("--seal", "c.json", 1)["pending"] == ["chars"]
    modes = {"quiet": [False, True], "report": ["all", "short"]}
    rule = {
        "anchors": [
            ({"needle": "X", "text": "aX"}, True, "public.txt", quote),
            ({"needle": "X", "text": "x"}, False, "public.txt", quote),
        ],
        "budget": 24,
        "modes": modes,
    }
    path.write_text(
        "RULES="
        + repr({"find": rule})
        + """
def observe(name,x,mode):
    found = x['needle'] in x['text']
    return not found if mode['quiet'] and mode['report']=='short' else found
"""
    )
    rows = invoke("--freeze", "modes.json")["decisions"][0]["probes"]
    assert len(rows) == 24 and all("mode" in r for r in rows)
    result = invoke("--seal", "modes.json", 1)
    assert len(result["violations"]) == 6 and not result["errors"]
    assert all(
        v["mode"] == {"quiet": True, "report": "short"} for v in result["violations"]
    )
    path.write_text(path.read_text().replace("'budget': 24", "'budget': 8"))
    assert not invoke("--freeze", "invalid.json", 1)
print("Verified generated alternatives, bounded selection, controls and ambiguity")
