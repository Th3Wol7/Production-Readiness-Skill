"""Find consumer vocabulary missing from a selected implementation. Read-only."""

import argparse
import re
from collections import defaultdict
from pathlib import Path

SKIP = {
    ".git",
    ".venv",
    ".readiness",
    "__pycache__",
    "venv",
    "node_modules",
    "dist",
    "build",
    "vendor",
    "target",
    "coverage",
    "out",
}
SUFFIXES = {
    ".md",
    ".txt",
    ".json",
    ".yaml",
    ".yml",
    ".toml",
    ".sql",
    ".html",
    ".py",
    ".js",
    ".jsx",
    ".mjs",
    ".ts",
    ".tsx",
    ".vue",
    ".svelte",
    ".go",
    ".rs",
    ".java",
    ".cs",
    ".kt",
    ".rb",
    ".php",
    ".swift",
    ".dart",
    ".c", ".h", ".cpp", ".hpp", ".cc", ".cjs", ".scala", ".ex", ".exs",
    ".css", ".scss", ".sh", ".ps1", ".lua", ".tf", ".kts", ".groovy",
}
ROUTE = re.compile(r"""(?<![\w/:])/[A-Za-z][\w./:{}-]*(?=["'?#\x60\s),]|$)""")
FIELD = re.compile(
    r"""(?:["']([A-Za-z_]\w{1,60})["']\s*[:\]]|(?:\.get\(\s*|\.pop\(\s*)["']([A-Za-z_]\w{1,60})["']|(?:^|[,{(])\s*([A-Za-z_]\w{1,60})\s*:(?!=))"""
)
WORD = re.compile(r"\b[A-Za-z_]\w*\b")


def files(root, *, launchers=False):
    for path in sorted(root.iterdir()):
        if path.name.startswith(".") or path.name in SKIP or path.is_symlink():
            continue
        if path.is_dir():
            yield from files(path, launchers=launchers)
        elif launchers and not path.suffix and path.is_file():
            with path.open("rb") as stream:
                if path.name == "Dockerfile" or stream.read(2) == b"#!":
                    yield path
        elif path.suffix.lower() in SUFFIXES and path.is_file():
            yield path


def inventory(root, providers):
    external = defaultdict(set)
    seen = set()
    implementation = set()
    omitted = []
    for path in files(root):
        rel = path.relative_to(root).as_posix()
        if path.stat().st_size > 1_000_000 or path.name.endswith(
            (".min.js", "-lock.json")
        ):
            omitted.append(rel)
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        if any(path == p or p in path.parents for p in providers):
            implementation.add(rel)
            seen.update(WORD.findall(text))
            seen.update(token.rstrip(".") for token in ROUTE.findall(text))
            continue
        for n, line in enumerate(text.splitlines(), 1):
            for token in ROUTE.findall(line):
                external[token.rstrip(".")].add(f"{rel}:{n}")
            for match in FIELD.finditer(line):
                external[match.group(match.lastindex)].add(f"{rel}:{n}")
    if not implementation:
        raise ValueError("Select at least one readable implementation file")
    return {
        key: sorted(external[key]) for key in sorted(external) if key not in seen
    }, omitted


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "implementation",
        nargs="+",
        type=Path,
        help="Server or producer paths relative to the app root",
    )
    args = parser.parse_args()
    root = Path.cwd().resolve()
    try:
        paths = [p.resolve(strict=True) for p in args.implementation]
        if any(root not in p.parents for p in paths):
            parser.error("Select a subset of the project, leaving consumers outside it")
        missing, omitted = inventory(root, paths)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print("Potential contract gaps. Confirm each against actual behavior.")
    for token, refs in missing.items():
        print(token, ", ".join(refs[:4]))
    if omitted:
        print("Skipped large or generated files:", ", ".join(omitted))
    print(
        "Review state transitions and implicit rules separately. Shared names do not prove coverage."
    )


if __name__ == "__main__":
    main()
