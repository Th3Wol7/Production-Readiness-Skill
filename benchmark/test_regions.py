"""Exercise repeated and competing identifiers using the installed scanner."""

import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(sys.argv[1]).resolve() / "scripts"))
import catalog
import history

with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    (root / "busy.py").write_text("heartbeat(lease, timeout, expired)\n")
    source = root / "jobs.py"
    source.write_text("heartbeat()\n" + "\n" * 50 + "heartbeat()\ntimeout()\nretry()\n")
    evidence = {}
    catalog.inspect(root, [], evidence)
    assert evidence["heartbeat"]["jobs.py"] == [1, 52]
    terms = {history.stem(t): {t} for t in evidence}
    query = "Recover stuck jobs on restart"
    result = history.operations(query, terms, evidence)
    assert result["queue.recovery"]["heartbeat"] == "jobs.py:52"
    evidence["heartbeat"]["jobs.py"] = [1]
    assert "queue.recovery" not in history.operations(query, terms, evidence)
    assert history.corroborate({"x"}, {"x": "drive:path:4"}) == {"x": "drive:path:4"}

print("Repeated identifiers, competing windows and separated evidence passed")
