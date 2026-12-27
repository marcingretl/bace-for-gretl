#!/usr/bin/env python3
"""Run the source-tree regression suite with a strict completion check."""
import argparse
import os
from pathlib import Path
import subprocess
import sys

TESTS = [
    ('parse_regression', 'All parsing regression checks passed.'),
    ('initial_model_regression', 'All initial-model regression checks passed.'),
    ('mc3_regression', 'All MC3 regression checks passed.'),
    ('ibic_regression', 'All IBIC regression checks passed.'),
    ('moments_regression', 'All posterior-moment regression checks passed.'),
    ('memory_regression', 'Completed selected fast/lean regression checks.'),
    ('enumeration_regression', 'All enumeration regression checks passed.'),
    ('prior_regression', 'All prior regression checks passed.'),
    ('sample_regression', 'All sample regression checks passed.'),
    ('examples_regression', 'All bundled-data example smoke checks passed.'),
]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--gretl', default='gretlcli')
    p.add_argument('--log-dir', type=Path)
    args = p.parse_args()
    root = Path(__file__).resolve().parent
    cli = str(Path(args.gretl).resolve()) if '/' in args.gretl else args.gretl
    env = dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1')
    if args.log_dir:
        args.log_dir.mkdir(parents=True, exist_ok=True)
    for test, marker in TESTS:
        result = subprocess.run([cli, '-b', test+'.inp'], cwd=root, env=env,
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                text=True, errors='replace')
        if args.log_dir:
            (args.log_dir/(test+'.log')).write_text(result.stdout)
        # Some gretl versions return status 0 after an execution error.
        if result.returncode or marker not in result.stdout:
            print(result.stdout, file=sys.stderr)
            print(f'FAIL {test}: status={result.returncode}, expected completion marker: {marker}', file=sys.stderr)
            return 1
        print(f'PASS {test}', flush=True)
    result = subprocess.run([sys.executable,'test_changelog.py'], cwd=root)
    if result.returncode:
        return result.returncode
    print('All BACE source-tree regression tests passed.', flush=True)
    return 0

if __name__ == '__main__':
    sys.exit(main())
