import unittest
from pathlib import Path
from build_dashboard import load_matches, build
import tempfile

ROOT=Path(__file__).resolve().parents[1]
class DatasetTests(unittest.TestCase):
    def test_records(self):
        rows=load_matches(ROOT/"ipl-matches.csv")
        self.assertEqual(len(rows),950)
        self.assertEqual(len({r["id"] for r in rows}),950)
        self.assertEqual({r["year"] for r in rows},set(range(2008,2023)))
        self.assertEqual(sum(not r["w"] for r in rows),4)
        self.assertEqual(sum(r["final"] for r in rows),15)
        self.assertFalse(any(r["a"]=="Delhi Daredevils" or r["b"]=="Delhi Daredevils" for r in rows))
    def test_build(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"index.html"
            build(ROOT/"ipl-matches.csv",path)
            self.assertEqual(path.read_bytes(),(ROOT/"index.html").read_bytes())

if __name__=="__main__":
    unittest.main()
