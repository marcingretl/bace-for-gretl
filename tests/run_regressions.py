#!/usr/bin/env python3
"""Run the source-tree regression suite with a strict completion check."""
import argparse
import os
import re
from pathlib import Path
import subprocess
import sys

TESTS = [
    ('rank_regression', 'All rank coverage regression checks passed.'),
    ('options_regression', 'All option validation regression checks passed.'),
    ('parse_regression', 'All parsing regression checks passed.'),
    ('initial_model_regression', 'All initial-model regression checks passed.'),
    ('mc3_regression', 'All MC3 regression checks passed.'),
    ('ibic_regression', 'All IBIC regression checks passed.'),
    ('moments_regression', 'All posterior-moment regression checks passed.'),
    ('memory_regression', 'Completed selected fast/lean regression checks.'),
    ('enumeration_regression', 'All enumeration regression checks passed.'),
    ('prior_regression', 'All prior regression checks passed.'),
    ('sample_regression', 'All sample regression checks passed.'),
    ('transform_regression', 'All transformation regression checks passed.'),
    ('jointness_regression', 'All jointness regression checks passed.'),
    ('boundary_regression', 'All boundary regression checks passed.'),
    ('discrete_effects_regression', 'All discrete-effects regression checks passed.'),
    ('contingency_regression', 'All contingency regression checks passed.'),
    ('examples_regression', 'All bundled-data example smoke checks passed.'),
]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--gretl', default='gretlcli')
    p.add_argument('--log-dir', type=Path)
    p.add_argument('--ukm1', action='store_true', help='run exhaustive and 500,000-step UK M1 regression only')
    args = p.parse_args()
    root = Path(__file__).resolve().parent
    cli = str(Path(args.gretl).resolve()) if '/' in args.gretl else args.gretl
    env = dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1')
    if args.log_dir:
        args.log_dir.mkdir(parents=True, exist_ok=True)
    if args.ukm1:
        subprocess.run([sys.executable, 'ukm1_reference.py'], cwd=root, env=env, check=True)
    selected = [('ukm1_regression','All UK M1 MC3 reference checks passed.')] if args.ukm1 else TESTS
    for test, marker in selected:
        result = subprocess.run([cli, '-b', test+'.inp'], cwd=root, env=env,
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                text=True, errors='replace')
        if args.log_dir:
            (args.log_dir/(test+'.log')).write_text(result.stdout)
        # Some gretl versions return status 0 after an execution error.
        sign_error = test == 'jointness_regression' and not (
            re.search(r'^x1,x3\s+-inf\s*$', result.stdout, re.M | re.I) and
            re.search(r'^x2,x3\s+\+?inf\s*$', result.stdout, re.M | re.I) and
            all(heading in result.stdout for heading in
                ('Strong substitutes:', 'Moderate substitutes:',
                 'Moderate complements:', 'Strong complements:')))
        if test == "jointness_regression":
            myq = result.stdout.partition("MYQ_REPORT_BEGIN")[2].partition("MYQ_REPORT_END")[0]
            sign_error = sign_error or not ("Strong complements:" in myq and
                re.search(r"^x1,x2\s+1(?:\.0+)?\s*$", myq, re.M))
        if result.returncode or marker not in result.stdout or 'chdtrc domain error' in result.stdout or sign_error:
            print(result.stdout, file=sys.stderr)
            print(f'FAIL {test}: status={result.returncode}, expected completion marker: {marker}', file=sys.stderr)
            return 1
        print(f'PASS {test}', flush=True)
    if args.ukm1:
        print('All UK M1 reference tests passed.', flush=True)
        return 0
    for script in ('test_changelog.py', 'test_release_tools.py'):
        result = subprocess.run([sys.executable, script], cwd=root)
        if result.returncode:
            return result.returncode
    print('All BACE source-tree regression tests passed.', flush=True)
    return 0

if __name__ == '__main__':
    sys.exit(main())
