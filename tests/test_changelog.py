import importlib.util
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('generator', ROOT / 'doc/generate_changelog.py')
g = importlib.util.module_from_spec(spec)
spec.loader.exec_module(g)


class ChangelogTests(unittest.TestCase):
    def test_archive(self):
        result = g.render((ROOT / 'ChangeLog.txt').read_text().splitlines(), historical=True)
        versions = re.findall(r'\\subsection\{Version ([^}]+)\}', result)
        self.assertEqual(versions, [
            '3.2', '3.11', '3.1', '3.0', '2.1', '2.0', '1.2', '1.1', '1.0',
        ])
        self.assertEqual(result.count(r'\begin{itemize}'), result.count(r'\end{itemize}'))

    def test_consolidated_release(self):
        result = g.render((ROOT / 'CHANGELOG.md').read_text().splitlines())
        self.assertIn(r'\subsection{[4.01]', result)
        self.assertIn(r'\subsection{[4.0]', result)
        self.assertNotIn(r'\subsection{[3.21]', result)
        self.assertIn('was an unreleased development version', result)
        self.assertIn(r'prob\_corr\_all', result)
        self.assertIn(r'prob\_corr\_rank', result)
        self.assertIn(r'ibic\_legacy', result)
        self.assertIn('Memory-efficient execution mode', result)
        self.assertEqual(result.count(r'\begin{itemize}'), result.count(r'\end{itemize}'))

    def test_releases(self):
        lines = ['# Changelog', '## [Unreleased]', '- Draft', '## [3.22] - 2026-12-24', '### Fixed', '- Fix `x_y` & 100%', '  continued.']
        result = g.render(lines)
        self.assertNotIn('Draft', result)
        self.assertIn(r'\texttt{x\_y} \& 100\% continued.', result)
        self.assertIn('Draft', g.render(lines, include_unreleased=True))


if __name__ == '__main__':
    unittest.main()
