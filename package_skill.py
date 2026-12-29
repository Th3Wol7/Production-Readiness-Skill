"""Build reproducible skill and plugin archives from the installer allowlist."""

import json
from pathlib import Path
from zipfile import ZipFile, ZipInfo

from install import FILES, SOURCE


def pack(output):
    manifest = SOURCE.parents[1] / "plugin.json"
    metadata = json.loads(manifest.read_text(encoding="utf-8"))
    name = SOURCE.name
    if metadata["name"] != name or not metadata["version"]:
        raise ValueError("invalid plugin identity")
    output.mkdir(exist_ok=True, parents=True)
    for plugin in (False, True):
        path = output / (name + ("-plugin" if plugin else "") + ".zip")
        prefix = "skills/" if plugin else ""
        entries = {prefix + name + "/" + f: SOURCE / f for f in FILES}
        if plugin:
            entries["plugin.json"] = manifest
            entries["assets/mark.svg"] = manifest.parent / "assets/mark.svg"
        with ZipFile(path, "w") as archive:
            for entry, source in entries.items():
                data = source.read_bytes().replace(b"\r\n", b"\n")
                archive.writestr(ZipInfo(entry), data)
        with ZipFile(path) as archive:
            if archive.testzip() or set(archive.namelist()) != set(entries):
                raise ValueError("invalid archive")
        print(path)


if __name__ == "__main__":
    pack(Path("dist"))
