#!/usr/bin/env python3
"""Exhaustive UK M1 HBIC reference, independent of BACE and gretl.
Requires Python standard library and a C++17 compiler (CXX, default c++).
The legacy target is a diagnostic only, never a valid common-sample posterior.
"""
import gzip
import math
import os
from pathlib import Path
import shlex
import subprocess
import tempfile
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent
NAMES = [f'm_{i}' for i in range(1, 5)] + [
    s + suffix for s in ('p', 'y', 'Rn') for suffix in ('', '_1', '_2', '_3', '_4')
] + ['const']
# Independent reference results from the 2026-12-27 investigation.
REFERENCE = {
    'legacy_mixed': (17425, -477.140427377, 7.710228612),
    'common82': (85145, -462.060175853, 10.272216335),
    'common86': (85145, -487.955546323, 10.156309125),
}


def main():
    dataset = ROOT.parent / 'examples' / 'UKM1.gdt'
    with gzip.open(dataset, 'rb') as f:
        xml = ET.parse(f).getroot()
    names = [v.attrib['name'] for v in xml.find('variables')]
    indices = [names.index(x) for x in ['m'] + NAMES[:-1]]
    rows = []
    for obs in list(xml.find('observations'))[:86]:
        fields = obs.text.split()
        rows.append(' '.join(fields[i] for i in indices) + ' 1')
    assert len(rows) == 86
    with tempfile.TemporaryDirectory(prefix='bace-ukm1-') as tmp:
        exe = Path(tmp) / 'ukm1_enum'
        cxx = shlex.split(os.environ.get('CXX', 'c++'))
        subprocess.run(cxx + ['-O3', '-std=c++17', str(ROOT/'ukm1_enumeration.cpp'),
                              '-o', str(exe)], check=True)
        result = subprocess.run([str(exe)], input='\n'.join(rows)+'\n',
                                text=True, capture_output=True, check=True)
    found = set()
    for line in result.stdout.splitlines():
        case, count, mask, h, prob, mean, *pip = line.split()
        assert case in REFERENCE and case not in found
        found.add(case)
        expected_mask, expected_h, expected_mean = REFERENCE[case]
        assert int(count) == 2**20 - 1 and int(mask) == expected_mask
        assert math.isclose(float(h), expected_h, abs_tol=2e-5, rel_tol=0)
        assert math.isclose(float(mean), expected_mean, abs_tol=2e-5, rel_tol=0)
        assert len(pip) == 20 and abs(sum(map(float,pip))-float(mean)) < 1e-8
        print(f'{case}: HBIC={float(h):.9f}, E[size|y]={float(mean):.9f}, '
              f'best mass={float(prob):.9f}, best mask='+','.join(
                  x for j,x in enumerate(NAMES) if int(mask)&(1<<j)))
        print('PIPs:', ', '.join(f'{x}={float(p):.6f}' for x,p in zip(NAMES,pip)))
    assert found == set(REFERENCE)
    print('All UK M1 exhaustive reference checks passed.')


if __name__ == '__main__':
    main()
