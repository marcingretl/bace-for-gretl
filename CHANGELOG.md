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

### Changed

- Report exact rank deficiencies explicitly rather than silently dropping
  candidate variables and changing the model search space.
- Move the historical release notes (1.0–3.21) out of the LaTeX manual into
  `ChangeLog.txt`. Maintain future release notes in this file.
- Generate the version-history appendix of the PDF manual from both
  changelog files when building the documentation.

### Tests

- Add parsing and setup regression tests, including a full-rank candidate
  design with a completely separated ordered-logit response.
