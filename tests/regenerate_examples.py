#!/usr/bin/env python3
"""Regenerate reference outputs from the freshly built local BACE package.

No installed BACE is used. Each example runs in a private directory with
one BLAS/OMP thread. Only after every full simulation and required PNG
has passed validation do we update the tracked reference files.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import xml.etree.ElementTree as ET
import zipfile

ROOT = Path(__file__).resolve().parents[1]
# Name, returned bundle(s), required Nrep for the unchanged full examples.
CASES = (
    ("BACE_sample", (("NELS", "res", 10000),)),
    ("FLS_41t72", (("FLS", "res", 3000000),)),
    ("UKM1", (("UK M1", "UKM1", 500000),)),
    ("UK_Inflation_1875-1991", (("UK inflation", "BACE_GUMFinal", 1000000),)),
    ("interval", (("Interval regression", "res", 10000),)),
    ("logit", (("Binary logit (none)", "RES_first", 10000),
               ("Binary logit (custom)", "RES", 10000))),
    ("priorIP", (("Custom prior (OLS)", "results_b", 10000),)),
    ("tobit", (("Tobit", "res", 10000),)),
)
PLOTS = {
    "BACE_sample": ("res", "NELS", {
        "MPD": "NELS_prior_probabilities", "MSD": "NELS_model_size",
        "CDF": "NELS_model_size_CDF", "fitted": "NELS_contingency",
        "Jointness": "NELS_jointness_myq", "PIP": "NELS_inclusions"}),
    "UKM1": ("UKM1", "UKM1", {"fitted": "UKM1-fitted", "predict": "UKM1-predict"}),
    "logit": ("RES", "logit_custom", {"MPD": "logit_custom-MPD", "MSD": "logit_custom-MSD"}),
}
MARK = "BACE_RELEASE_RESULT"
NUM = r"(?:[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?|NA|nan)"
ROW = re.compile(r"^" + MARK + r"\|([^|\n]+)\|(\d+)\|(\d+)\|(" + NUM +
                 r")\|(" + NUM + r")\|(" + NUM + r")\|(" + NUM + r")$", re.M | re.I)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_spec():
    return dict(line.split(" = ", 1) for line in
                (ROOT / "BACE.spec").read_text().splitlines() if " = " in line)


def input_files():
    return (sorted((ROOT / "examples").glob("*.inp")) +
            sorted((ROOT / "examples").glob("*.gdt")) +
            sorted((ROOT / "src").glob("*.inp")) +
            [ROOT / x for x in ("library_BACE.inp", "pkg.inp", "BACE.spec",
                               "tests/regenerate_examples.py")])


def package_version():
    pkg = ET.parse(ROOT / "BACE.gfn").getroot().find("gretl-function-package")
    spec = read_spec()
    if (pkg.findtext("version"), pkg.findtext("date"), pkg.attrib["minver"]) != (
            spec["version"], spec["date"], spec["min-version"]):
        raise RuntimeError("Stale BACE.gfn: rebuild from BACE.spec first")
    return spec["version"]


def quote(path):
    # Hansl quoted strings: use forward slashes, including on Windows.
    return '"' + Path(path).as_posix().replace('"', '\\"') + '"'


def create_script(name, entries, case_dir, source_smoke=False):
    code = (ROOT / "examples" / (name + ".inp")).read_text()
    # Resolve bundled datasets explicitly, not via a globally installed BACE.
    code = re.sub(r'^open (\S+) --frompkg=BACE --quiet\s*$',
                  lambda m: "open " + quote(ROOT / "examples" / m[1]) + " --quiet",
                  code, flags=re.M)
    code = re.sub(r'^include BACE\.gfn\s*$',
                  'include ../library_BACE.inp' if source_smoke else 'include ./BACE.gfn',
                  code, flags=re.M)
    # Force progress/plot settings only, never modify statistical settings.
    # All plots for the manual come from the returned bundles below.
    code = re.sub(r'\bdo_plot=1\b', 'do_plot=0', code)
    if source_smoke:
        code = re.sub(r'\bNrep\s*=\s*(?:N|\d+\*?\^?\d*)', 'Nrep=1500', code)
    # Automatic CLI plots are normally off; make this explicit at each
    # actual call (all example calls have a single _() option bundle).
    # Avoid adding duplicate keys to the priorIP example.
    code = re.sub(r'(?m)^((?!\s*#).*?\bBACE\([^\n]*?_\()',
                  lambda m: m[1] + ('' if name == 'priorIP' else 'do_plot=0, '), code)
    if source_smoke and name not in ("FLS_41t72", "UKM1", "UK_Inflation_1875-1991"):
        code = re.sub(r'(?m)^((?!\s*#).*?\bBACE\([^\n]*?_\()',
                      lambda m: m[1] + "Nrep=1500, ", code)
    code += '\nset force_decpoint on\n'
    for label, var, nrep in entries:
        code += f'assert({var}.mc3_completed)\n'
        code += f'assert({var}.mc3_iterations=={var}.Nrep)\n'
        code += f'assert({var}.mc3_failed_proposals==0)\n'
        if not source_smoke:
            code += f'assert({var}.Nrep=={nrep})\n'
        code += (f'printf "{MARK}|{label}|%d|%d|%.6f|%.6f|%.6f|%.6f\\n", '
                 f'{var}.Nrep, {var}.post_n_models_accepted, {var}.prob_corr_all, '
                 f'{var}.prob_corr_rank, {var}.mod_size_av, {var}.mod_size_sd\n')
    if name in PLOTS and not source_smoke:
        var, prefix, _ = PLOTS[name]
        code += f'{var}.plotspec = {quote(case_dir / (prefix + ".png"))}\nBACE_Plot(&{var})\n'
    code += 'printf "BACE_RELEASE_COMPLETE\\n"\n'
    return code


def valid_png(path):
    if not path.is_file():
        return False
    data = path.read_bytes()
    return (len(data) > 40 and data[:8] == b"\x89PNG\r\n\x1a\n"
            and data[12:16] == b"IHDR"
            and int.from_bytes(data[16:20], "big") > 0
            and int.from_bytes(data[20:24], "big") > 0
            and data[-8:-4] == b"IEND")


def render_table(rows, version):
    def value(x):
        return "--" if x.lower() in ("na", "nan") else x
    lines = [
        "% Generated by tests/regenerate_examples.py; do not edit.",
        r"\begin{table}[htbp]", r"\centering\small",
        r"\caption{Probability diagnostics for the BACE " + version + r" reference runs.}",
        r"\label{tab:example_prob_corr}",
        r"\begin{tabular}{lrrr}\hline\hline",
        r"Example & Post-burn-in models & All models & Ranking\\\hline",
    ]
    for label, _, count, allcorr, rankcorr, _, _ in rows:
        lines.append(f"{label} & {count} & {value(allcorr)} & {value(rankcorr)}" + r"\\")
    lines += [r"\hline\hline", r"\end{tabular}", r"\end{table}", ""]
    return "\n".join(lines)


def render_excerpts(log):
    """Refer to exact line ranges in the generated NELS output, never copy numbers."""
    lines = log.splitlines()

    def find(prefix, start=0):
        return next(i for i in range(start, len(lines)) if lines[i].strip().startswith(prefix))

    def stop_blank(start):
        return next(i for i in range(start+1, len(lines)) if not lines[i].strip())

    def divider(start):
        return next(i for i in range(start+1, len(lines)) if lines[i].strip() == "----------------------------------")

    ranges = {}
    i = find("Model type:")
    ranges["Settings"] = (i, divider(i))
    i = find("The initial model:")
    ranges["Initial"] = (i, divider(i))
    i = find("Prior:", divider(i))
    ranges["Size"] = (i, divider(i))
    i = find("Posterior moments (")
    ranges["Moments"] = (i, stop_blank(i))
    cut = find("cut1", ranges["Moments"][1])
    ranges["Cuts"] = (cut-1, stop_blank(cut))
    i = find("Posterior average marginal effects")
    ranges["AME"] = (i, divider(i))
    i = find("Posterior probability of models:")
    ranks = find("Best models ranking:", i)
    ranges["CDF"] = (i, ranks)
    ranges["Ranking"] = (ranks, divider(ranks))
    i = find("Contingency table")
    ranges["Contingency"] = (i, divider(i))
    i = find("Best specifications (MLE")
    model = find("Model 1:", i)
    ranges["Best"] = (model, divider(model))
    out = ["% Generated from BACE_sample.txt by tests/regenerate_examples.py."]
    for name, (start, end) in ranges.items():
        while end > start and not lines[end-1].strip():
            end -= 1
        if start >= end:
            raise RuntimeError(f"Empty NELS output excerpt: {name}")
        out.append(r"\newcommand{\BACEExample" + name + "}{" +
                   r"\VerbatimInput[fontsize=\scriptsize,firstline=" + str(start+1) +
                   ",lastline=" + str(end) + r"]{../examples/BACE_sample.txt}}")
    return "\n".join(out) + "\n"


def verify_release():
    version = package_version()
    receipt = ROOT / "examples/release_examples.json"
    manifest = json.loads(receipt.read_text())
    if manifest["version"] != version or manifest["gfn_sha256"] != digest(ROOT / "BACE.gfn"):
        raise RuntimeError("Reference runs are stale: run make release-examples")
    expected = {str(p.relative_to(ROOT)) for p in input_files()}
    if set(manifest["inputs"]) != expected:
        raise RuntimeError("Reference input inventory changed")
    outputs = {f"examples/{name}.txt" for name, _ in CASES}
    outputs |= {"doc/PNG/" + dst + ".png" for _, _, plots in PLOTS.values() for dst in plots.values()}
    outputs |= {"doc/Example_results.tex", "doc/Example_output.tex"}
    if set(manifest["outputs"]) != outputs:
        raise RuntimeError("Reference output inventory is incomplete")
    for group in ("inputs", "outputs"):
        for rel, sha in manifest[group].items():
            if digest(ROOT / rel) != sha:
                raise RuntimeError(f"Stale {group}: {rel}")
    # Release archive must contain the same package, built manual, and
    # examples (not an older zip with the same filename).
    with zipfile.ZipFile(ROOT / "BACE.zip") as z:
        if z.testzip() is not None:
            raise RuntimeError("ZIP CRC check failed")
        files = {"BACE.gfn": ROOT / "BACE.gfn", "BACE.pdf": ROOT / "doc/BACE.pdf"}
        files.update({rel: ROOT / rel for rel in {p for p in expected if p.startswith("examples/")} | {f"examples/{name}.txt" for name, _ in CASES}})
        files["examples/release_examples.json"] = receipt
        for rel, file in files.items():
            if z.read("BACE/" + rel) != file.read_bytes():
                raise RuntimeError(f"Archive member is stale: {rel}")
    print("PASS release metadata, reference fingerprints and ZIP contents.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gretl", default="gretlcli")
    parser.add_argument("--source-smoke", action="store_true",
                        help="exercise the runner without the GFN/PNG or publishing outputs")
    parser.add_argument("--verify", action="store_true", help="verify reference files and final ZIP")
    args = parser.parse_args()
    if args.verify:
        verify_release()
        return
    cli = str(Path(args.gretl).resolve()) if "/" in args.gretl else args.gretl
    version = read_spec()["version"] if args.source_smoke else package_version()
    env = dict(os.environ, LC_ALL="C", OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
    rows, staged = [], []
    with tempfile.TemporaryDirectory(prefix="bace-release-") as tmp:
        tmp = Path(tmp)
        if args.source_smoke:
            shutil.copytree(ROOT / "src", tmp / "src")
            shutil.copy2(ROOT / "library_BACE.inp", tmp)
        for name, entries in CASES:
            private = tmp / name
            private.mkdir()
            if not args.source_smoke:
                shutil.copy2(ROOT / "BACE.gfn", private)
            script = private / (name + ".inp")
            script.write_text(create_script(name, entries, private, args.source_smoke))
            print(f"Running {name}...", flush=True)
            run = subprocess.run([cli, "-b", script.name], cwd=private, env=env,
                                 stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                 text=True, errors="replace")
            result = ROW.findall(run.stdout)
            complete = re.search(r"^BACE_RELEASE_COMPLETE\s*$", run.stdout, re.M)
            if (run.returncode or not complete or len(result) != len(entries) or
                    [r[0] for r in result] != [e[0] for e in entries] or
                    (not args.source_smoke and [int(r[1]) for r in result] != [e[2] for e in entries]) or
                    "chdtrc domain error" in run.stdout):
                (ROOT / (name + ".failed.log")).write_text(run.stdout)
                raise RuntimeError(f"{name} failed; see {name}.failed.log")
            if not args.source_smoke and not re.search(
                    r"^BACE " + re.escape(version) + r",", run.stdout, re.M):
                raise RuntimeError(f"{name}: wrong package version in output")
            rows.extend(result)
            log = private / (name + ".txt")
            log.write_text(run.stdout, encoding="utf-8", newline="\n")
            if name == "BACE_sample":
                excerpt = tmp / "Example_output.tex"
                excerpt.write_text(render_excerpts(run.stdout))
                staged.append((excerpt, ROOT / "doc/Example_output.tex"))
            staged.append((log, ROOT / "examples" / log.name))
            if name in PLOTS and not args.source_smoke:
                _, prefix, plots = PLOTS[name]
                for suffix, dst in plots.items():
                    path = private / f"{prefix}-{suffix}.png"
                    if not valid_png(path):
                        raise RuntimeError(f"{name}: missing or invalid required plot {path.name}")
                    staged.append((path, ROOT / "doc/PNG" / (dst + ".png")))
            print(f"PASS {name}", flush=True)
        if args.source_smoke:
            print("Source runner smoke passed; no release files written.")
            return
        table = tmp / "Example_results.tex"
        table.write_text(render_table(rows, version))
        staged.append((table, ROOT / "doc/Example_results.tex"))
        manifest = {
            "version": version,
            "gfn_sha256": digest(ROOT / "BACE.gfn"),
            "runtime": subprocess.check_output([cli, "--version"], env=env, text=True, stderr=subprocess.STDOUT),
            "inputs": {str(p.relative_to(ROOT)): digest(p) for p in
                       input_files()},
            "outputs": {str(dst.relative_to(ROOT)): digest(src) for src, dst in staged},
            "rows": rows,
        }
        receipt = tmp / "release_examples.json"
        receipt.write_text(json.dumps(manifest, indent=2) + "\n")
        staged.append((receipt, ROOT / "examples/release_examples.json"))
        for src, dst in staged:
            shutil.copy2(src, dst)
    print("All reference examples and manual figures regenerated.")


if __name__ == "__main__":
    main()
