import json
import tempfile
import unittest
from pathlib import Path

from blind import evaluate, score


class BlindTrial(unittest.TestCase):
    def test_freeze_and_grade(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            key, seed, copy, lock = (root / n for n in ("key", "seed", "copy", "lock"))
            for folder in key, seed, copy:
                folder.mkdir()
            (key / "severity.json").write_text('{"bad":"high","good":"control"}')
            script = key / "judge.py"
            script.write_text(
                "import json, sys\nfrom pathlib import Path\n"
                "print(json.dumps({'bad':Path(sys.argv[1]).name=='copy','good':True}))"
            )
            evaluate("freeze", key, seed, lock, [])
            with self.assertRaises(FileExistsError):
                evaluate("freeze", key, seed, lock, [])
            result = evaluate("grade", key, seed, lock, [copy])
            self.assertEqual(result["copy"]["fixed"], 1)
            self.assertEqual(result["copy"]["residual"], 0)
            (seed / "new").touch()
            with self.assertRaises(ValueError):
                evaluate("grade", key, seed, lock, [copy])
            (seed / "new").unlink()
            script.write_text("print('{}')")
            with self.assertRaises(ValueError):
                evaluate("grade", key, seed, lock, [copy])
            with self.assertRaises(ValueError):
                evaluate("freeze", key, seed, root / "other", [])

    def test_weight_and_controls(self):
        levels = json.loads('{"a":"high","b":"medium","c":"control"}')
        initial = {"a": False, "b": False, "c": True}
        result = score(levels, initial, {"a": False, "b": True, "c": False})
        self.assertEqual(result["residual"], 5)
        self.assertEqual(result["possible"], 7)
        self.assertEqual(result["broken_controls"], ["c"])
        with self.assertRaises(ValueError):
            score(levels, initial, {})


if __name__ == "__main__":
    unittest.main()
