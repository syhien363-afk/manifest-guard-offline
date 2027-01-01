import json
import tempfile
import unittest
from pathlib import Path
from manifest_guard.__main__ import create, verify, validate_manifest, unique_pairs

class ManifestTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / "project"
        self.root.mkdir()
        self.manifest = Path(self.temp.name) / "manifest.json"
        (self.root / "a.txt").write_text("hello")

    def test_pass(self):
        create(self.root, self.manifest)
        self.assertEqual(verify(self.root, self.manifest, True)["status"], "PASS")

    def test_change(self):
        create(self.root, self.manifest)
        (self.root / "a.txt").write_text("changed")
        self.assertEqual(verify(self.root, self.manifest)["changed"], ["a.txt"])

    def test_missing(self):
        create(self.root, self.manifest)
        (self.root / "a.txt").unlink()
        self.assertEqual(verify(self.root, self.manifest)["missing"], ["a.txt"])

    def test_unexpected(self):
        create(self.root, self.manifest)
        (self.root / "b.txt").write_text("new")
        self.assertEqual(verify(self.root, self.manifest, True)["unexpected"], ["b.txt"])

    def test_traversal(self):
        with self.assertRaises(ValueError):
            validate_manifest({"version":1, "files":{"../escape":"0"*64}})

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            json.loads('{"a":1,"a":2}', object_pairs_hook=unique_pairs)

if __name__ == "__main__":
    unittest.main()
