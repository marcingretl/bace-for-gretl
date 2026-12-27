"""Small deterministic tests of the release tooling (no gretl required)."""
import importlib.util
from pathlib import Path
import tempfile
import unittest

P = Path(__file__).with_name("regenerate_examples.py")
spec = importlib.util.spec_from_file_location("release", P)
r = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r)


class ReleaseTools(unittest.TestCase):
    def test_marker_and_table(self):
        log = "BACE_RELEASE_RESULT|NELS|10000|13|0.990000|NA|10.000000|0.500000\n"
        rows = r.ROW.findall(log)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0][1:3], ("10000", "13"))
        self.assertIn("NELS & 13 & 0.990000 & --", r.render_table(rows, "4.0"))
        self.assertFalse(r.ROW.findall('printf "BACE_RELEASE_RESULT|NELS|10000|13|0.99|NA|10|0.5"'))

    def test_full_scripts_keep_counts(self):
        with tempfile.TemporaryDirectory() as d:
            for name, entries in r.CASES:
                code = r.create_script(name, entries, Path(d))
                self.assertIn("include ./BACE.gfn", code)
                self.assertNotIn("--frompkg=BACE", code)
                for _, var, nrep in entries:
                    self.assertIn(f"assert({var}.Nrep=={nrep})", code)
                self.assertIn("BACE_RELEASE_COMPLETE", code)
            smoke = r.create_script("FLS_41t72", r.CASES[1][1], Path(d), True)
            self.assertIn("Nrep=1500", smoke)
            self.assertNotIn("assert(res.Nrep==3000000)", smoke)

    def test_png_rejects_empty_or_text(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "figure.png"
            self.assertFalse(r.valid_png(p))
            p.write_text("fake")
            self.assertFalse(r.valid_png(p))


if __name__ == "__main__":
    unittest.main()
