#!/usr/bin/env python3
"""Compare the MYQ-corrected 4.01 reference with the stabilized 4.01.

Only two reporting matrices may change in a saved result. Derived
jointness values may change representation from +/-999 to +/-infinity.
Validate coverage independently from the retained counts. Plot scripts
are checked, not rendered. --full preserves original replication counts.
"""
import argparse
import math
from pathlib import Path
import tempfile
import xml.etree.ElementTree as ET

from compare_myq import CASES, EXPENSIVE, ROOT, normalized, run_case


def fields(path):
    return {n.attrib["key"]: n for n in ET.parse(path).getroot()}


def matrix(node):
    m = node.find("gretl-matrix")
    cols = int(m.attrib["cols"])
    vals = list(map(float, m.text.split()))
    assert len(vals) == int(m.attrib["rows"]) * cols
    return [vals[i:i+cols] for i in range(0, len(vals), cols)]


def check_coverage(f):
    n = int(f["Nrep"].text) - int(f["Nburn"].text)
    counts = [round(row[0]*n) for row in matrix(f["models_probs_cum"])]
    R = int(f["post_n_models_accepted"].text)
    assert len(counts) == R and counts[-1] == n
    assert all(0 < x <= n for x in counts)
    assert all(a < b for a,b in zip(counts, counts[1:]))
    ranks = {R} | {r for r in (5,25,50,75,100) if r <= R}
    for pct in (50,75,90,95,99):
        ranks.add(next(i for i,c in enumerate(counts,1) if 100*c >= pct*n))
    assert matrix(f["models_probs_percents"]) == [[r,counts[r-1]/n] for r in sorted(ranks)]
    ix = list(range(1, R+1, max(1,R//100)))
    if ix[-1] != R:
        ix.append(R)
    assert matrix(f["models_probs_cdf"]) == [[counts[r-1]/n,r] for r in ix]


def compare(a, b, entries):
    bundles = infinity = 0
    for j,(label,_,_) in enumerate(entries):
        x,y = fields(a/f"bundle{j}.xml"),fields(b/f"bundle{j}.xml")
        assert x.keys() == y.keys(), label
        changed = {k for k in x if normalized(x[k]) != normalized(y[k])}
        assert changed <= {"models_probs_cdf","models_probs_percents"}, (label,changed)
        check_coverage(y)
        ja,jb = a/f"joint{j}.xml",b/f"joint{j}.xml"
        assert ja.exists() == jb.exists()
        if ja.exists():
            u,v = fields(ja),fields(jb)
            assert u.keys() == v.keys()
            for k in u:
                assert u[k].find("gretl-matrix").attrib == v[k].find("gretl-matrix").attrib
                for ra,rb in zip(matrix(u[k]),matrix(v[k])):
                    for old,new in zip(ra,rb):
                        if k in {"J1","J2","J3","J4","J5"} and abs(old)==999:
                            assert new == math.copysign(math.inf,old), (label,k,old,new)
                            infinity += 1
                        else:
                            assert old==new or (math.isnan(old) and math.isnan(new)), (label,k,old,new)
        print(f"  {label}: exact estimation bundle, coverage oracle PASS (changed {sorted(changed)})",flush=True)
        bundles += 1
    old = {p.name:p for p in a.glob("*.plt")}
    new = {p.name:p for p in b.glob("*.plt")}
    # New code can skip a wholly undefined jointness image, or add an
    # inclusion/CDF script for a singleton.
    allowed = ("-CDF.plt","-PIP.plt","-Jointness.plt")
    for p in old.keys() | new.keys():
        if not p.endswith(allowed):
            assert p in old and p in new and old[p].read_bytes()==new[p].read_bytes(),p
    for p in new:
        s = new[p].read_text()
        if p.endswith("-CDF.plt"):
            assert "Cumulative Posterior Model Mass" in s
        if p.endswith("-Jointness.plt"):
            assert "set cbrange" in s
    return bundles,infinity,len(new)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline",required=True,type=Path)
    parser.add_argument("--gretl",default="gretlcli")
    parser.add_argument("--full",action="store_true")
    args = parser.parse_args()
    cli = str(Path(args.gretl).resolve()) if "/" in args.gretl else args.gretl
    totals=[0,0,0]
    print("SCRIPT-ONLY: gnuplot version-query test double; no PNG rendering",flush=True)
    with tempfile.TemporaryDirectory(prefix="bace-401-stabilize-") as tmp:
        for name,entries in CASES:
            print(f"{name} ({'short' if name in EXPENSIVE and not args.full else 'full'}):",flush=True)
            a=run_case(args.baseline.resolve(),Path(tmp)/f"{name}-old",name,entries,cli,args.full,False)
            b=run_case(ROOT,Path(tmp)/f"{name}-new",name,entries,cli,args.full,True)
            totals=[x+y for x,y in zip(totals,compare(a,b,entries))]
    print(f"PASS: {totals[0]} exact estimation bundles; {totals[1]} signed infinities; {totals[2]} plot scripts inspected")

if __name__=="__main__":
    main()
