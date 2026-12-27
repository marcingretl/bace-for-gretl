#!/usr/bin/env python3
"""Check the real GFN with the supported gretl runtime, not source includes."""
import argparse
import os
from pathlib import Path
import subprocess

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--gretl", default="gretlcli")
args = parser.parse_args()
cli = str(Path(args.gretl).resolve()) if "/" in args.gretl else args.gretl
root = Path(__file__).resolve().parent
result = subprocess.run([cli, "-b", "package_smoke.inp"], cwd=root,
                        env=dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1"),
                        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
print(result.stdout, end="")
if result.returncode or "All packaged API smoke checks passed." not in result.stdout or "chdtrc domain error" in result.stdout:
    raise SystemExit("Packaged API smoke failed")
