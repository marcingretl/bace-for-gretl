#!/usr/bin/env python3
"""Compare 4.0 and 4.01 example bundles and derived jointness matrices.

Run with an unchanged 4.0 source tree. No installed package or gnuplot
renderer is needed. By default use full NELS, logit, and other short
examples; shorten the three expensive cases. --full uses all original
replication counts. The release generator remains responsible for PNGs.
"""
import argparse
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import xml.etree.ElementTree as ET

from compare_cleanup import normalized
from regenerate_examples import CASES, PLOTS, ROOT, create_script

EXPENSIVE = {"FLS_41t72", "UKM1", "UK_Inflation_1875-1991"}
# A version-query-only test double lets gretl write .plt without
# pretending to render a graph. Unexpected renderer calls fail.
STUB = """#!/usr/bin/env python3
import sys
if sys.argv[1:] in [['--version'], ['-V']]:
    print('gnuplot 6.0 patchlevel 6')
elif len(sys.argv)==3 and sys.argv[1]=='-e' and 'GPVAL_VERSION' in sys.argv[2]:
    print('6.0.6')
else:
    sys.exit(1)
"""


def run_case(source, work, name, entries, cli, full, corrected):
    work.mkdir(parents=True)
    shutil.copytree(source / "src", work / "src")
    shutil.copy2(source / "library_BACE.inp", work)
    case = work / name
    case.mkdir()
    short = name in EXPENSIVE and not full
    code = create_script(name, entries, case, source_smoke=short)
    code = code.replace("include ./BACE.gfn", "include ../library_BACE.inp")
    code = code.replace(".png\"", ".plt\"")
    # For shortened UKM1, the release source smoke skips plotting;
    # normal NELS and logit use their real plot scripts in both trees.
    for j, (_, var, _) in enumerate(entries):
        # Clear only the scratch-dependent plot destination before saving.
        if name in PLOTS and not short and var == PLOTS[name][0]:
            code += f'\n{var}.plotspec = "comparison.plt"\n'
        code += f'\nassert(bwrite({var},"{case / f"bundle{j}.xml"}")==0)\n' 
        code += f'''
if {var}.do_joint
    bundle J{j}
    scalar n{j} = {var}.Nrep-{var}.Nburn
    assert(n{j}=={var}.mc3_retained_draws)
    loop measure=1..7 --quiet
        {var}.do_joint = measure
        matrix J = BACE_jointness_measure({var})
        string key = sprintf("J%d",measure)
        J{j}[key] = J
    endloop
    assert(bwrite(J{j},"{case / f"joint{j}.xml"}")==0)
endif
'''
        if corrected:
            # Direct, unexpanded half-count formula on reconstructed
            # counts, evaluated independently of the corrected function.
            code += f'''
if {var}.do_joint
    matrix P = {var}.with_const == 1 ? {var}.Post_Results[2:,1] : {var}.Post_Results[,1]
    loop i=1..{var}.k --quiet
        loop l=i+1..{var}.k --quiet
            scalar a = round(n{j}*{var}.jointness_m[i,l])
            scalar b = round(n{j}*P[i])-a
            scalar c = round(n{j}*P[l])-a
            scalar d = n{j}-a-b-c
            assert(min({{a,b,c,d}})>=0)
            scalar ad = (a+0.5)*(d+0.5)
            scalar bc = (b+0.5)*(c+0.5)
            matrix MY = J{j}.J7
            assert(abs(MY[i,l]-(ad-bc)/(ad+bc-0.5))<1e-12)
        endloop
    endloop
endif
'''
    code += '\nprintf "MYQ_COMPARE_COMPLETE\\n"\n'
    (case / "case.inp").write_text(code)
    home = work / "home"
    home.mkdir()
    bindir = work / "bin"
    bindir.mkdir()
    stub = bindir / "gnuplot"
    stub.write_text(STUB)
    stub.chmod(0o755)
    env = dict(os.environ, LC_ALL="C", OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1",
               HOME=str(home), PATH=str(bindir)+os.pathsep+os.environ.get("PATH",""))
    env.pop("GRETL_DOTDIR", None)
    run = subprocess.run([cli, "-b", "case.inp"], cwd=case, env=env,
                         text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    (case / "run.log").write_text(run.stdout)
    if run.returncode or not re.search(r"^MYQ_COMPARE_COMPLETE\s*$", run.stdout, re.M):
        raise RuntimeError(f"{name}: {source}\n{run.stdout[-6000:]}")
    if name in PLOTS and not short:
        _, prefix, plots = PLOTS[name]
        expected = {f"{prefix}-{suffix}.plt" for suffix in plots}
        actual = {p.name for p in case.glob("*.plt")}
        if not expected <= actual:
            raise RuntimeError(f"{name}: missing plot scripts {expected-actual}\n{run.stdout[-2000:]}")
    return case


def compare_case(before, after, entries):
    changed = 0
    for j, (label, _, _) in enumerate(entries):
        a = ET.parse(before / f"bundle{j}.xml").getroot()
        b = ET.parse(after / f"bundle{j}.xml").getroot()
        if normalized(a) != normalized(b):
            x = {n.attrib["key"]: normalized(n) for n in a}
            y = {n.attrib["key"]: normalized(n) for n in b}
            diff = [k for k in x.keys() | y.keys() if x.get(k) != y.get(k)]
            raise AssertionError(f"{label}: changed estimation bundle keys: {diff}")
        ja, jb = before / f"joint{j}.xml", after / f"joint{j}.xml"
        if ja.exists() != jb.exists():
            raise AssertionError(f"{label}: different jointness availability")
        if ja.exists():
            x = {n.attrib["key"]: normalized(n) for n in ET.parse(ja).getroot()}
            y = {n.attrib["key"]: normalized(n) for n in ET.parse(jb).getroot()}
            assert x.keys() == y.keys() == {f"J{i}" for i in range(1,8)}
            assert all(x[f"J{i}"] == y[f"J{i}"] for i in range(1,7)), label
            changed += x["J7"] != y["J7"]
        print(f"  {label}: exact bundle, other measures unchanged", flush=True)
    # Check actual plotted grid scripts, not a mock plot backend.
    old_plots = {p.name: p for p in before.glob("*.plt")}
    new_plots = {p.name: p for p in after.glob("*.plt")}
    assert old_plots.keys() == new_plots.keys()
    the_jointness = [n for n in old_plots if n.endswith("-Jointness.plt")]
    for n in old_plots:
        a, b = old_plots[n].read_bytes(), new_plots[n].read_bytes()
        if n not in the_jointness:
            assert a == b, f"unrelated plot changed: {n}"
    if the_jointness:
        assert all(old_plots[n].read_bytes() != new_plots[n].read_bytes()
                   for n in the_jointness), "expected corrected MYQ plot data"
    return changed, len(old_plots)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", required=True, type=Path)
    parser.add_argument("--gretl", default="gretlcli")
    parser.add_argument("--full", action="store_true")
    args = parser.parse_args()
    print("SCRIPT-ONLY: gnuplot version-query test double; no PNG rendering", flush=True)
    cli = str(Path(args.gretl).resolve()) if "/" in args.gretl else args.gretl
    total_changed = total_plots = 0
    with tempfile.TemporaryDirectory(prefix="bace-myq-") as tmp:
        for name, entries in CASES:
            print(f"{name} ({'short' if name in EXPENSIVE and not args.full else 'full'}):", flush=True)
            a = run_case(args.baseline.resolve(), Path(tmp)/f"{name}-old", name, entries, cli, args.full, False)
            b = run_case(ROOT, Path(tmp)/f"{name}-new", name, entries, cli, args.full, True)
            changed, plots = compare_case(a, b, entries)
            total_changed += changed
            total_plots += plots
    assert total_changed > 0
    print(f"PASS: {total_changed} corrected MYQ matrices, {total_plots} compared plot scripts; no PNG rendering")


if __name__ == "__main__":
    main()
