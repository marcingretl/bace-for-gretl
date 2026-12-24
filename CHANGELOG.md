# Changelog

All notable changes after version 3.21 will be documented here.
For versions 1.0–3.21, see [ChangeLog.txt](ChangeLog.txt).

## [Unreleased]

### Fixed

- Separate validation of the candidate design from maximum-likelihood
  estimability of the complete model. Diagnose rank deficiency without
  fitting the full regression.
- Identify binary, ordered and multinomial models using an intercept-only
  specification. Retain the estimator's category labels and cut-point names.
- Check candidate-model dimensions after removing the response, its explicit
  lag duplicates and the constant; validate prior model size only for priors
  that use it, and calculate the default against the cleaned candidate pool.
- Correct the integer-response check and reject negative Poisson counts.
- Validate the number of response variables and report the first parsing
  error instead of overwriting it with subsequent checks.
- Report unnamed prior inclusion probabilities via a function error, rather
  than returning a string from the void setup function.

- Initialize the chain only from a successfully fitted specification with
  a finite log model weight. Keep the mask, coefficient estimates and
  starting-model metadata consistent, including full and intercept-only
  models, ordered cut points and censoring diagnostics.
- Calculate custom model-prior weights using the actual model mask,
  including selected dependent-variable lags.
- Include admissible models without candidate regressors in forecast
  averages, model-size frequencies, ranked cut points and their posterior
  moments. For ordered cut-point-only models, obtain forecast probabilities
  directly from their constant fitted probabilities.

### Changed

- Report exact rank deficiencies explicitly rather than silently dropping
  candidate variables and changing the model search space.
- Move the historical release notes (1.0–3.21) out of the LaTeX manual into
  `ChangeLog.txt`. Maintain future release notes in this file.
- Generate the version-history appendix of the PDF manual from both
  changelog files when building the documentation.

- For `alpha=1`, draw the initial inclusion mask from the model prior,
  conditional on a nonempty model when required, without duplicate
  regressors. The same seed need not reproduce earlier random starts.
- Fall back to prior draws if significance-based initialization fails;
  bound initialization to 100 candidate attempts and skip repeated failed
  specifications. A deterministic `alpha=0` start is tried once.
- Record the initial method, named inclusion mask, model size, candidate
  and fit counts, and most recent initialization failure in the bundle.

### Tests

- Add parsing and setup regression tests, including a full-rank candidate
  design with a completely separated ordered-logit response.
- Add initial-model regression checks for all model priors, sparse and
  large masks, all supported estimator/link configurations, bounded
  retry, initial-model printing, dynamic log weights and fast/lean
  forecast agreement.
