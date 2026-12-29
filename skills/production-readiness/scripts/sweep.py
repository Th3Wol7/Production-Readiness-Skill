"""Locate decisions worth testing, without copying source into the output."""
import json
from pathlib import Path
import re

from discover import files

PATTERNS = {
    "identity": r"\b(?:casefold|lower|upper|strip|normalize|canonicalize|toLowerCase|trim)\s*\(",
    "joins": r"\b(?:JOIN|MERGE|UNIQUE|DISTINCT|groupby|setdefault|groupBy|dedup)\b",
    "input": r"\b(?:decode|loads|parse|read_text|split|splitlines|from_json|deserialize)\s*\(",
    "selection": r"\b(?:LIKE|LIMIT|OFFSET|ORDER BY|sorted|slice|sort|truncate)\b|\[:\d+",
    "writes": r"\b(?:INSERT|UPDATE|DELETE|commit|replace|rename|write_text|write_bytes|unlink|save)\b",
    "history": r"\b(?:compare|diff|previous|baseline|before|after|retry|status|state|expires|expired|cancel)\b",
    "output": r"\b(?:export|render|serialize|writerow|writerows|format|dumps|to_csv|to_json|print)\b",
}
RULES = {key: re.compile(pattern, re.I) for key, pattern in PATTERNS.items()}


def scan(root):
    found = {}
    for path in files(root):
        rel = path.relative_to(root)
        if path.suffix.lower() in {".md", ".txt", ".json", ".toml", ".yaml", ".yml"}:
            continue
        if any(part in {"test", "tests", "__tests__", "fixtures"} for part in rel.parts):
            continue
        if path.name.startswith("test_") or path.name.endswith(("_test.py", ".min.js")):
            continue
        if path.stat().st_size > 1_000_000:
            continue
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
        for name, rule in RULES.items():
            hits = [i for i, line in enumerate(lines, 1) if rule.search(line)]
            if hits:
                found.setdefault(name, {})[rel.as_posix()] = hits
    return found


if __name__ == "__main__":
    print(json.dumps(scan(Path.cwd()), sort_keys=True))
