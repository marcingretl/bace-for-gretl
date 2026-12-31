# BACE for gretl

**Bayesian Averaging of Classical Estimates (BACE)** is an open-source function package for [gretl](https://gretl.sourceforge.net/), written in **hansl**. It provides model averaging for linear regression and a broad range of discrete, censored, and other limited-dependent-variable models.

BACE combines classical parameter estimation (OLS or maximum likelihood) with approximations to Bayesian model probabilities. This makes it possible to account for **model uncertainty** without having to estimate a separate full Bayesian model for every candidate specification.

**Version:** 4.01  
**Minimum gretl version:** 2026a  
**Authors:** Marcin Błażejowski and Jacek Kwiatkowski  
**Official project:** [SourceForge](https://sourceforge.net/projects/bace-for-gretl/)  
**Documentation:** [BACE manual (PDF)](https://gretl.sourceforge.net/current_fnfiles/unzipped/BACE.pdf)

## Release history

- [CHANGELOG.md](CHANGELOG.md) — changes since version 3.21 and future releases.
- [ChangeLog.txt](ChangeLog.txt) — archived release history for versions 1.0–3.21.

## Supported models

- Linear regression (OLS)
- Binary logit and probit
- Ordered logit and ordered probit
- Multinomial logit
- Poisson regression
- Tobit regression
- Interval regression

## Main features

- **Model uncertainty:** model probabilities, posterior inclusion probabilities (PIPs), and rankings of the most probable specifications.
- **Model-averaged estimates:** coefficient estimates and associated measures of uncertainty across competing models.
- **Efficient model-space exploration:** MC³ (Markov chain Monte Carlo model composition) sampling.
- **Flexible model priors:** binomial, beta-binomial, and custom prior inclusion probabilities.
- **Alternative evidence approximations:** BIC, Haughton's BIC (HBIC), information-matrix-based BIC (IBIC), its legacy variant (`ibic_legacy`), and extended BIC (EBIC).
- **Jointness analysis:** measures of complementarity and substitutability between explanatory variables, including variants based on Doppelhofer–Weeks, Ley–Steel, Strachan, and Yule's Q.
- **Prediction and visualization:** model-averaged forecasts and plots of model probabilities, variable inclusion, jointness, and other results.
- **Interpretation of nonlinear models:** model-averaged odds ratios and marginal effects where supported.
- **Two interfaces:** a graphical user interface in gretl and a programmable interface for hansl scripts.

## Installation

The easiest method is to install BACE from within gretl:

**File → Function packages → On server**, then select **BACE**.

Alternatively, in the gretl console or a hansl script, run:

```hansl
pkg install BACE
```

After installation, load the package using:

```hansl
include BACE.gfn
```

You can also install a locally downloaded package archive:

```hansl
pkg install /path/to/BACE.zip --local
```

The package works with gretl on GNU/Linux, macOS, and Windows. Consult the manual for model-specific requirements and optional dependencies.

## Quick start

The following hansl example uses the **NELS** dataset distributed with the package and performs model averaging for an ordered probit specification:

```hansl
include BACE.gfn
open nels.gdt --frompkg=BACE --quiet

set seed 1000000
list X = 2..14

# Estimate an ordered probit BACE model with jointness analysis
bundle res = BACE(psechoice, X, _(model_type="probit", do_joint="myq"))

# Print and plot the results
BACE_Print(&res)
BACE_Plot(&res)
```

The `BACE()` function returns a gretl bundle, allowing results to be saved, inspected, printed, or plotted later. The `model_type="probit"` setting selects probit estimation; gretl distinguishes binary and ordered responses according to the dependent variable.

Starting with BACE 3.21, the default execution mode (`mode="lean"`)
reduces memory use by recomputing model predictions during averaging.
Use `mode="fast"` to cache predictions during MC³ instead, trading higher
memory use for potentially shorter execution time. Both modes use the
same posterior weights and model-averaging procedure.

In BACE 4.0, each MC³ iteration records one state, including
self-transitions and rejected proposals. The default
`fit_error_policy="abort"` stops if a candidate cannot be estimated or scored.
Scripts may explicitly choose `"exclude_separation"` (only certified
coordinate separation in binary/ordered logit or probit) or `"exclude"`
(all diagnosed fit/scoring failures). Exclusion changes the computational
support and does not guarantee convergence to the intended posterior.
Consult `mc3_fit_failures` and the transition diagnostics in the result
bundle.

**IBIC compatibility note:** `bic_type="ibic"` (3) uses the
sample-size-normalised information matrix of Bollen et al. (2012),
implemented via the log determinant of the full-sample coefficient covariance
matrix. Earlier BACE versions used the full information matrix together with
an explicit sample-size penalty. Use `bic_type="ibic_legacy"` (5) to reproduce
that calculation. The default HBIC (2) and the EBIC identifier (4) are unchanged.

**Posterior moments:** BACE averages standard
errors using centered, scaled mixtures rather than differences of raw
second moments. Binary and ordered logit retain the ordinary
`oddsratios` matrix and also return `log_oddsratios` (log of the posterior
arithmetic mean and log of the posterior SD) and `oddsratio_status`
(range diagnostics). An unrepresentable ordinary OR moment does not
exclude its model or change the model weights.

## Public functions

| Function | Purpose |
| --- | --- |
| `BACE()` | Runs model averaging and returns a results bundle. |
| `BACE_GUI()` | Provides the graphical interface to the package. |
| `BACE_Print()` | Prints estimates and summary results from a BACE bundle. |
| `BACE_Plot()` | Generates graphs from a BACE bundle. |

For the full list of options, including model priors, MC³ controls, forecasts, graphics, and jointness measures, see the [BACE manual](https://gretl.sourceforge.net/current_fnfiles/unzipped/BACE.pdf).

## Source code and documentation

This repository includes the package sources and supporting materials:

- `src/` — hansl source files
- `doc/` — documentation sources and related material
- `examples/` — example scripts and data
- `BACE.gfn` — gretl function package
- `BACE.zip` — installable package archive
- `BACE.spec`, `BACE.xml`, `Makefile` — package and build metadata
- `LICENSE` — license text

Additional resources:

- [Official SourceForge project](https://sourceforge.net/projects/bace-for-gretl/)
- [SVN source repository](https://sourceforge.net/p/bace-for-gretl/code/)
- [BACE package documentation (PDF)](https://gretl.sourceforge.net/current_fnfiles/unzipped/BACE.pdf)
- [SourceForge issue tracker](https://sourceforge.net/p/bace-for-gretl/tickets/)

## BACE 4.01: corrected jointness and model coverage

MYQ applies the half-count adjustment to integer contingency-table counts
from all retained MC³ states, including self-transitions. BACE 4.0 and
earlier applied it to normalized probabilities. Estimation, sampling,
posterior inclusion probabilities, raw joint frequencies and the other
six jointness formulae are unchanged (infinities are now represented as
actual signed infinities). Existing complete result bundles
with joint frequencies and Nrep/Nburn can be reprinted and replotted with
the corrected package without repeating estimation.

The cumulative posterior model mass now includes the final visited
model and reports the first rank crossing each coverage threshold.
The jointness report uses measure-specific bands (including MYQ);
heatmaps use fixed bounds for YQ/MYQ. Automatic plotting is independent
of verbosity. To refresh the stored coverage fields of an older bundle,
rerun its original estimation with the same seed and options.

## Migration to BACE 4.0

See the migration appendix in `doc/Migration.tex` for posterior-target
changes, common-sample estimation, preprocessing, odds-ratio diagnostics
and the independent UK M1 reference. Preserve BACE 3.x and the original
inputs for archival reproduction; rerun affected analyses with the
new package. Regenerate the reference outputs and manual figures on the
release runtime using the procedure below.

## Development validation

Run the source-tree regression suite before packaging:

```sh
make test GRETLCLI="$(command -v gretlcli)"
make GRETLCLI="$(command -v gretlcli)"
cd tests
OMP_NUM_THREADS=1 gretlcli -b package_smoke.inp
```

See [tests/VALIDATION.md](tests/VALIDATION.md) for exact-enumeration
coverage, numerical and sample checks, benchmark methodology, and the
remaining release checks. The benchmark can be repeated independently
of the regression suite using `tests/benchmark.py`.

An optional, longer UK M1 reference suite independently enumerates all
1,048,575 admissible masks, then compares a full 500,000-step MC3 run
against the exact common-sample posterior. It requires a C++17 compiler
(`CXX`, default `c++`):

```sh
make test-ukm1 GRETLCLI="$(command -v gretlcli)"
```

## Release preparation

From a clean source tree, with the supported gretl runtime and gnuplot
available:

```sh
make test GRETLCLI="$(command -v gretlcli)"
make release-examples GRETLCLI="$(command -v gretlcli)"
make GRETLCLI="$(command -v gretlcli)"
make release-check GRETLCLI="$(command -v gretlcli)"
```

The example target runs all eight scripts with their full replication
counts, including the 3-million-draw FLS example.
It updates the reference text files, NELS and UK M1 figures, custom-prior
figures, and generated LaTeX table/excerpts only after all runs and
required images pass. The manifest records the gretl runtime, model
counts, correlations, and SHA-256 fingerprints of the package, example
inputs and generated outputs. The release check compares these with
the ZIP contents and runs the actual GFN API smoke test.

Before submission, follow the interactive GUI and visual review checklist
in [tests/RELEASE.md](tests/RELEASE.md). Do not publish until both those
checks and the automated checks pass.

## Reference

If you use BACE in academic work, please cite:

> Błażejowski, M., & Kwiatkowski, J. (2026). *BACE: A gretl Package for Model Averaging in Bounded Dependent Variable Models*. **Journal of Statistical Software, 117**(4). https://doi.org/10.18637/jss.v117.i04

```bibtex
@article{BlazejowskiKwiatkowski2026,
  author  = {Błażejowski, Marcin and Kwiatkowski, Jacek},
  title   = {BACE: A gretl Package for Model Averaging in Bounded Dependent Variable Models},
  journal = {Journal of Statistical Software},
  year    = {2026},
  volume  = {117},
  number  = {4},
  doi     = {10.18637/jss.v117.i04}
}
```

## License

BACE is distributed under the **GNU General Public License, version 3 (GPLv3)**. See [LICENSE](LICENSE) for the license text.

## Repository status

**SourceForge SVN is the authoritative development repository.** This GitHub repository is a manually updated mirror intended to make the source code and its history easier to discover and browse. Please report issues through the [SourceForge tracker](https://sourceforge.net/p/bace-for-gretl/tickets/).
