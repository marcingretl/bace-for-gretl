# Stage V validation (against SVN r200)

This is a development validation, not a release declaration. The package
version and minimum supported gretl version have not been changed.

## Numerical and statistical coverage

Run `make test GRETLCLI=/path/to/gretlcli`. The runner checks completion
markers as well as process status, since a gretl execution error can
otherwise be missed. The regression suite uses fixed seeds and one
BLAS/OMP thread.

- Existing parsing, initial-model, transition accounting, IBIC, posterior
  moments and fast/lean regression checks remain in the suite.
- Exact enumeration: 20 combinations of five information criteria and
  four model priors for linear regression; eight additional specifications
  covering binary and ordered logit/probit, multinomial logit, Poisson,
  Tobit and interval regression. Separate gretl fits provide reference
  log weights, normalized probabilities and inclusion quantities. The
  largest absolute sampled model probability discrepancy across the 28
  runs was 0.00449 (100,000 MC3 iterations per run).
- Prior validation: size-mass normalization and calibration with up to
  1,200 candidates, including conditional nonempty masks; full BACE runs
  with N=1,088 and K=451 for binomial and beta-binomial model priors.
  The EBIC effective prior is checked against the actual score penalty.
- Common sample: independently fit all 16 masks in a dynamic regression
  with and without a ten-observation holdout; compare BIC, fitted values
  and forecasts. Check restricted time-series samples, missing values
  and one-sided interval censoring bounds.
- Example smoke tests: NELS, FLS, UKM1, UK inflation, birthweight and
  Tobit datasets, including uniform and custom priors.
- Public API smoke script: ordered-logit full-result XML round trip,
  printing and the GUI entry point invoked from the CLI.

## Benchmark

Synthetic ordered logit: N=1,800, K=9, five response categories,
100,000 MC3 iterations, 10% burn-in, BIC, scalar custom prior
p=sqrt(N)/(1+sqrt(N)), two runs per configuration. All 512 candidate
masks were visited and retained in each run. Linux, local gretl 2025a,
one BLAS/OMP thread. Baseline is the supplied pre-refactoring source
archive, not SVN r200.

| Configuration | Median wall time (s) | Median BACE time (s) | Median peak RSS (MiB) |
|---|---:|---:|---:|
| Pre-refactoring lean | 6.800 | 6.767 | 16.54 |
| Stage V lean | 7.269 | 7.237 | 17.86 |
| Stage V fast | 4.192 | 4.143 | 88.85 |

These measurements were taken during Stage V before final documentation
and package-smoke additions. RSS is whole-process peak memory, not
incremental model-cache memory. Changes to the sampler can produce
different chains even with the same seed. These are illustrative
measurements, not claims about 10-million-iteration Wikinomia runs or
performance on every problem. Reproduce using, for example:

```sh
python3 tests/benchmark.py --gretl /path/to/gretlcli \
  --baseline /path/to/pre-refactoring/trunk --baseline-mode lean \
  --current . --case ordered --nobs 1800 --k 9 --nrep 100000 \
  --repeat 3 --out benchmark_results
```

## Interpretation and release gates

The implemented EBIC score still uses BIC + gamma*log(C(K,s)).
This is the historical BACE parameterization; it is not the
2*gamma parameterization of Chen and Chen. The change to reported
effective priors fixes a reporting inconsistency, not the score
formula. Dynamic analyses that previously compared unequal samples
must be rerun. The prior calibration is numerically stable but
the package still uses approximate model evidence and classical
estimators; separation and other failures remain subject to the
explicit failure policy.

The source suite, source-level full XML round trip and GFN generation
with DTD validation were exercised with local gretl 2025a. The package
itself correctly requires gretl 2026a or newer; the source-level tests
do not establish compatibility of every runtime API with the current
release. Plot calls were exercised but rendered plots could not be
inspected without gnuplot. The complete interactive GUI, regenerated
PDF and packaged smoke test must be checked on the supported gretl
version before release. The common-sample change does not constitute
a separate validation of transformation/standardization leakage in
holdout forecasts (`data_trans`).
