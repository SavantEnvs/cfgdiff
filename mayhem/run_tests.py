#!/usr/bin/python3
"""run_tests.py — run cfgdiff's own unittest suite plus known-answer checks; print a parseable summary.

Invoked through the /mayhem/cfgdiff-tests ELF launcher (which puts /mayhem first on PYTHONPATH), so the
tests exercise the checked-out cfgdiff.py (what a PATCH edits).
"""
import os
import sys
import tempfile
import unittest

SRC = os.environ.get("SRC", "/mayhem")
sys.path.insert(0, SRC)
import cfgdiff  # noqa: E402


class KnownAnswer(unittest.TestCase):
    """Exact normalized output for fixed inputs (a no-op patch cannot satisfy these)."""

    def _diff(self, cls, text, ordered=False, **kw):
        with tempfile.NamedTemporaryFile("w", suffix=".conf") as f:
            f.write(text)
            f.flush()
            d = cls(f.name, ordered=ordered, **kw)
        self.assertIsNone(d.error)
        out = d.readlines()
        return [x.decode() if isinstance(x, bytes) else x for x in out]

    def test_json_sorted(self):
        self.assertEqual(self._diff(cfgdiff.JSONDiff, '{"b": 1, "a": [2]}'),
                         ['{\n', '    "a": [\n', '        2\n', '    ],\n', '    "b": 1\n', '}'])

    def test_json_ordered(self):
        self.assertEqual(self._diff(cfgdiff.JSONDiff, '{"b": 1, "a": 2}', ordered=True),
                         ['{\n', '    "b": 1,\n', '    "a": 2\n', '}'])

    def test_json_error(self):
        with tempfile.NamedTemporaryFile("w") as f:
            f.write("{not json")
            f.flush()
            d = cfgdiff.JSONDiff(f.name)
        self.assertIn("JSONDecodeError", d.error)

    def test_yaml_sorted(self):
        self.assertEqual(self._diff(cfgdiff.YAMLDiff, "b: 1\na: [x, y]\n"),
                         ['a:\n', '- x\n', '- y\n', 'b: 1\n'])

    def test_ini_sorted(self):
        self.assertEqual(self._diff(cfgdiff.INIDiff, "[s2]\nz=1\ny=2\n[s1]\nk=v\n"),
                         ['[s1]\n', 'k = v\n', '\n', '[s2]\n', 'y = 2\n', 'z = 1\n', '\n'])

    def test_xml_sorted(self):
        self.assertEqual(self._diff(cfgdiff.XMLDiff, "<r><b/><a x='1'/></r>"),
                         ['<r>\n', '  <a x="1"/>\n', '  <b/>\n', '</r>\n'])

    def test_conf_sorted(self):
        self.assertEqual(self._diff(cfgdiff.ConfigDiff, "b = 2\n# c\na = 1\n"),
                         ['a = 1\n', 'b = 2\n'])

    def test_zone_sorted(self):
        out = self._diff(cfgdiff.ZoneDiff,
                         "$TTL 300\n@ IN SOA ns. host. 1 2 3 4 5\n@ IN NS ns.\nwww IN A 10.0.0.1\n")
        self.assertEqual(out[-1].split(), ['www', '300', 'IN', 'A', '10.0.0.1'])

    def test_reconf_exports(self):
        import reconfigure.configs
        out = self._diff(cfgdiff.ReconfigureDiff, "/srv 10.0.0.0/8(rw)\n",
                         parser=reconfigure.configs.ExportsConfig)
        self.assertEqual(''.join(out).split(), ['"/srv"', '10.0.0.0/8(rw)'])


def main():
    os.chdir(SRC)
    suite = unittest.TestSuite()
    suite.addTests(unittest.defaultTestLoader.discover("tests", top_level_dir="tests"))
    suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(KnownAnswer))
    result = unittest.TextTestRunner(verbosity=1).run(suite)
    tests = result.testsRun
    failed = len(result.failures) + len(result.errors) + len(result.unexpectedSuccesses)
    skipped = len(result.skipped)
    passed = tests - failed - skipped
    print(f"RUNTESTS tests={tests} passed={passed} failed={failed} skipped={skipped}")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
