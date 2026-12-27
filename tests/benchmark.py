#!/usr/bin/env python3
"""Reproducible Linux CLI benchmark of BACE source trees (not a unit test).

Run e.g. python3 benchmark.py --gretl /usr/local/bin/gretlcli \
    --baseline /path/to/old/trunk --current .. --repeat 3
Times include CLI startup; peak RSS uses wait4 (KiB on Linux). Different
revisions can visit different model sets even with the same seed. Report
visited counts, do not interpret elapsed-time ratios as equal-work speedups.
"""
import argparse
import csv
import os
from pathlib import Path
import re
import statistics
import subprocess
import tempfile
import time


def run(root, cli, mode, nobs, k, nrep, case, logfile):
    mode_opt = f', mode="{mode}"' if mode != 'legacy' else ''
    response = ('series y = (z > -1.5)+(z > -.5)+(z > .5)+(z > 1.5)'
                if case == 'ordered' else 'series y = z')
    mt = 'logit' if case == 'ordered' else 'linear'
    script = f'''set verbose off
include library_BACE.inp
nulldata {nobs}
set seed 982143
list X = null
loop j=1..{k}
    series x$j = normal()
    X += x$j
endloop
series z = normal()
{response}
scalar p = sqrt($nobs)/(1+sqrt($nobs))
set seed 123456789
set stopwatch
bundle M = BACE(y,X,_(model_type="{mt}",model_prior="custom",psi=p, \\
    bic_type="bic",alpha=1,Nrep={nrep},burn=10,Nrank=5, \\
    verbosity=0,show_progress=0,do_plot=0{mode_opt}))
printf "BENCHMARK %.8f %d %d\\n",$stopwatch,M.post_n_models,M.post_n_models_accepted
'''
    with tempfile.NamedTemporaryFile('w', suffix='.inp', delete=False) as f:
        f.write(script)
        scriptpath = f.name
    try:
        env = dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1', LC_ALL='C')
        start = time.perf_counter()
        with logfile.open('wb') as log:
            proc = subprocess.Popen([cli, '-b', scriptpath], cwd=root, env=env,
                                    stdout=log, stderr=subprocess.STDOUT)
            _, status, usage = os.wait4(proc.pid, 0)
            proc.returncode = os.waitstatus_to_exitcode(status)
        elapsed = time.perf_counter()-start
        text = logfile.read_text(errors='replace')
        match = re.search(r'BENCHMARK ([0-9.]+) (\d+) (\d+)',text)
        if proc.returncode or not match:
            raise RuntimeError(f'Benchmark failed; inspect {logfile}')
        return (elapsed, float(match[1]), int(usage.ru_maxrss), int(match[2]), int(match[3]))
    finally:
        Path(scriptpath).unlink(missing_ok=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--gretl', default='gretlcli')
    p.add_argument('--baseline', type=Path)
    p.add_argument('--baseline-mode', choices=['legacy','lean','fast'], default='legacy')
    p.add_argument('--current', type=Path, default=Path(__file__).resolve().parent.parent)
    p.add_argument('--repeat', type=int, default=3)
    p.add_argument('--nobs', type=int, default=1800)
    p.add_argument('--k', type=int, default=9)
    p.add_argument('--nrep', type=int, default=100000)
    p.add_argument('--case', choices=['linear','ordered'], default='ordered')
    p.add_argument('--out', type=Path, default=Path('benchmark_results'))
    args = p.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    configs = [('current_lean', args.current.resolve(),'lean'),('current_fast',args.current.resolve(),'fast')]
    if args.baseline:
        configs.insert(0,('baseline',args.baseline.resolve(),args.baseline_mode))
    cli = str(Path(args.gretl).resolve()) if '/' in args.gretl else args.gretl
    rows=[]
    # Interleave configurations to reduce bias from changing host load.
    for i in range(args.repeat):
        for name,root,mode in configs:
            logfile=args.out/f'{name}_{i+1}.log'
            result=run(root,cli,mode,args.nobs,args.k,args.nrep,args.case,logfile)
            row=(name,i+1,*result)
            rows.append(row)
            print(row,flush=True)
    with (args.out/'results.csv').open('w',newline='') as f:
        w=csv.writer(f); w.writerow(['case','repeat','wall_s','bace_s','peak_rss_kib','visited','retained_models']); w.writerows(rows)
    for name,_,_ in configs:
        rr=[r for r in rows if r[0]==name]
        print(f'{name}: median wall={statistics.median(r[2] for r in rr):.3f}s; '
              f'BACE={statistics.median(r[3] for r in rr):.3f}s; '
              f'RSS={statistics.median(r[4] for r in rr)/1024:.2f} MiB')

if __name__ == '__main__':
    main()
