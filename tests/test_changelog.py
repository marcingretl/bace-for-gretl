import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('generator', ROOT / 'doc/generate_changelog.py')
g = importlib.util.module_from_spec(spec)
spec.loader.exec_module(g)


class ChangelogTests(unittest.TestCase):
    def test_archive(self):
        result = g.render((ROOT / 'ChangeLog.txt').read_text().splitlines(), historical=True)
        self.assertEqual(result.count(r'\subsection{Version '), 10)
        self.assertIn(r'prob\_corr\_all', result)
        self.assertEqual(result.count(r'\begin{itemize}'), result.count(r'\end{itemize}'))

    def test_releases(self):
        lines = ['# Changelog', '## [Unreleased]', '- Draft', '## [3.22] - 2026-12-24', '### Fixed', '- Fix `x_y` & 100%', '  continued.']
        result = g.render(lines)
        self.assertNotIn('Draft', result)
        self.assertIn(r'\texttt{x\_y} \& 100\% continued.', result)
        self.assertIn('Draft', g.render(lines, include_unreleased=True))


if __name__ == '__main__':
    unittest.main()
