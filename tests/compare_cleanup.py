#!/usr/bin/env python3
"""Compare complete Stage VI / VI.5 serialized result bundles.

Run with an unchanged Stage VI source tree and the same gretl for both.
Only bundle-key order is ignored, never values, attributes or array order.
The temporary test trees contain no installed GFN and do not alter inputs.
"""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
CASES = ('linear', 'binary', 'ordered')


def normalized(node):
    children = list(node)
    if node.tag == 'gretl-bundle':
        children.sort(key=lambda child: child.attrib['key'])
    return (node.tag, tuple(sorted(node.attrib.items())),
            (node.text or '').strip(), tuple(normalized(c) for c in children))


def snapshot(source, where, gretl):
    where.mkdir()
    shutil.copytree(source / 'src', where / 'src')
    shutil.copy2(source / 'library_BACE.inp', where)
    tests = where / 'tests'
    tests.mkdir()
    shutil.copy2(ROOT / 'tests/cleanup_snapshot.inp', tests)
    env = dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1',
               BACE_SNAPSHOT_DIR=str(where))
    result = subprocess.run([gretl, '-b', 'cleanup_snapshot.inp'],
                            cwd=tests, env=env, text=True,
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if result.returncode or 'All cleanup snapshots written.' not in result.stdout:
        raise RuntimeError(result.stdout)
    return {case: ET.parse(where / f'cleanup_{case}.xml').getroot()
            for case in CASES}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--baseline', required=True, type=Path)
    parser.add_argument('--gretl', default='gretlcli')
    args = parser.parse_args()
    gretl = str(Path(args.gretl).resolve()) if '/' in args.gretl else args.gretl
    with tempfile.TemporaryDirectory(prefix='bace-cleanup-') as tmp:
        base = snapshot(args.baseline.resolve(), Path(tmp) / 'before', gretl)
        new = snapshot(ROOT, Path(tmp) / 'after', gretl)
        for case in CASES:
            a = {n.attrib['key']: normalized(n) for n in base[case]}
            b = {n.attrib['key']: normalized(n) for n in new[case]}
            if a.keys() != b.keys():
                raise AssertionError(f'{case}: removed {a.keys()-b.keys()}; added {b.keys()-a.keys()}')
            mismatches = [k for k in a if a[k] != b[k]]
            if mismatches:
                raise AssertionError(f'{case}: changed XML items: {mismatches}')
            print(f'PASS {case}: all {len(a)} bundle keys, shapes, names and values unchanged')
    print('All cleanup snapshot comparisons passed.')


if __name__ == '__main__':
    main()
