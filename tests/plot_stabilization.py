#!/usr/bin/env python3
"""Exercise singleton plots, silent printing and collision-free defaults.

No installed GFN is required. The version-query stub never renders PNG.
"""
import argparse
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

from compare_myq import ROOT, STUB

CODE = r'''
set verbose off
include library_BACE.inp
nulldata 120
set seed 423
series x1 = normal()
series y = x1+normal()
series x2 = normal()
list X = x1 x2
bundle B = BACE(y,X,_(Nrep=1,Nrank=1,burn=0,model_prior="none",verbosity=0,do_plot=1,do_joint=6,plotspec="silent.plt"))
assert(B.post_n_models_accepted==1)
# Explicit call, twice with the default basename.
BACE_Plot(&B)
BACE_Plot(&B)
printf "PLOT_STABILIZATION_COMPLETE\n"
'''

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gretl",default="gretlcli")
    args = parser.parse_args()
    cli = str(Path(args.gretl).resolve()) if "/" in args.gretl else args.gretl
    with tempfile.TemporaryDirectory(prefix="bace-plots-") as tmp:
        work = Path(tmp)
        shutil.copytree(ROOT/"src",work/"src")
        shutil.copy2(ROOT/"library_BACE.inp",work)
        (work/"test.inp").write_text(CODE)
        (work/"home").mkdir()
        (work/"bin").mkdir()
        stub=work/"bin"/"gnuplot"
        stub.write_text(STUB)
        stub.chmod(0o755)
        env=dict(os.environ,LC_ALL="C",HOME=str(work/"home"),
                 PATH=str(work/"bin")+os.pathsep+os.environ.get("PATH",""),
                 OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1")
        env.pop("GRETL_DOTDIR",None)
        r=subprocess.run([cli,"-b","test.inp"],cwd=work,env=env,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
        assert not r.returncode and re.search(r"^PLOT_STABILIZATION_COMPLETE$",r.stdout,re.M),r.stdout
        assert "Posterior moments (unconditional" not in r.stdout
        assert not list(work.rglob("silent-Jointness.plt"))
        pips=list(work.rglob("*-PIP.plt"))
        cdfs=list(work.rglob("*-CDF.plt"))
        assert len(pips)==len(cdfs)==3, (pips,cdfs,r.stdout)
        for p in pips:
            s=p.read_text()
            assert "set cbrange [0:1]" in s and "set xrange [-0.5:0.5]" in s and "set yrange [-0.5:1.5]" in s,s
            assert re.search(r"nan",s,re.I),s
        for p in cdfs:
            s=p.read_text()
            assert "Cumulative Posterior Model Mass" in s and "set yrange [0:1.02]" in s,s
            data=s.split("\n")
            assert any(line.split()==["0","0"] for line in data) and any(line.split()==["1","1"] for line in data),s
        print("PASS silent automatic plots, singleton grids, CDF origin/endpoint, two distinct default sets (scripts only)")
if __name__=="__main__":
    main()
