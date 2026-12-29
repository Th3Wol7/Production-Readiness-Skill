"""Reproduce the offline index from checksum-pinned upstream release records."""
import argparse
import hashlib
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
MANIFEST = HERE / "benchmark/upstreams.json"
INDEX = HERE / "skills/production-readiness/knowledge/history.json"
SKIP = re.compile(r"\b(?:cve|security|vulnerability|exploit|xss|csrf|dos|typos?|readme|changelog|revert|bump|docs?|documentation|typo|improvements?|formatting|spelling|unittests?|test(?:s|ing)?|testcases?|dependencies|backport|lint|ci|typing|type hints?|typings?|typo|annotations?|docstrings?|examples|mypy|readme|sphinx|release notes|tutorial|renovate|links?|typecheck|type checking)\b|fix\(deps", re.I)
FIX = re.compile(r"\b(?:fix(?:ed|es|ing)?|bugfix|bug in|regression in|resolved a bug)\b", re.I)
STOP = set("""a about above after again all also an and any are as at avoid be been before being between both bug bugs bugfix by can cause caused causes causing change changed correctly could data did do does during each ensure error errors fails failure failing fix fixes fixed fixing for from get had has have if in incorrect incorrectly instead into is issue issues it its just like longer make made more must new no not now of on only or other out over possible prevent previously problem properly regression related return returns set should so some support than that the their then there these they this those through to two under up use used using value values was were when where which while will with without would wrong you result results would raises raised raise sometimes added cases case missing same version given certain handling handle due may might https github com http see api pr allow add type function method class option attribute arguments use also called call calling parameter following""".split())


def entries(lines):
    for index, line in enumerate(lines):
        if not re.match(r"^(?:[-*] |\| \[| +\* | +Fixed )", line) or not FIX.search(line):
            continue
        parts = [line]
        for following in lines[index + 1:index + 9]:
            if not following.strip() or not following.startswith(" ") or following.lstrip().startswith("* "):
                break
            parts.append(following.strip())
        text = " ".join(parts)
        if SKIP.search(text) or not FIX.search(text[:125]):
            continue
        ticket = re.search(r"(?<![a-zA-Z0-9])(?:#|:issue:\x60)([1-9]\d{1,7})\b", text)
        text = re.split(r"(?i)\b(?:thanks|contributed by|credit to)\b| by \[| by @|, \[@", text)[0]
        text = re.sub(r"https?://[^\s)>]+|(?:by )?@[\w-]+|\b[0-9a-f]{7,}\b", " ", text)
        text = re.split(r" \([A-Z][\w.-]+ [A-Z][\w.-]+\) ", text)[0]
        tokens = re.findall(r"\b[a-zA-Z][a-zA-Z0-9_]{2,43}\b", text.lower())
        tags = sorted(set(tokens[:48]) - STOP)
        if len(tags) >= 3:
            yield index + 1, ticket[1] if ticket else "", tags


def build(folder):
    sources = {}
    cases = []
    seen = set()
    tickets = set()
    for key, meta in sorted(json.loads(MANIFEST.read_bytes()).items()):
        raw = (folder / (key + ".raw")).read_bytes()
        if hashlib.sha256(raw).hexdigest() != meta["sha256"]:
            raise ValueError("Unexpected input " + key)
        project = meta["path"].split("/")[1]
        for line, number, tags in entries(raw.decode().splitlines()):
            signature = tuple(tags)
            if signature in seen or (number and (project, number) in tickets):
                continue
            seen.add(signature)
            tickets.add((project, number))
            sources[key] = meta["path"]
            cases.append([key, line, number, tags])
    return (json.dumps({"sources": sources, "cases": cases}, separators=(",", ":")) + "\n").encode()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    result = build(args.folder)
    if args.check:
        if INDEX.read_bytes().replace(b"\r\n", b"\n") != result:
            raise SystemExit("Index drift")
    else:
        INDEX.write_bytes(result)
    print(len(json.loads(result)["cases"]), "distinct signatures")
