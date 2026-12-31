# Changelog

All notable changes starting with version 4.0 are documented here.
Version 3.2 was the last official release before 4.0. For the historical
changelog, see [ChangeLog.txt](ChangeLog.txt).

## [4.01] - 2026-12-31

### Fixed

- Correct modified Yule's Q (MYQ): reconstruct integer contingency
  counts from retained-state inclusion frequencies and apply the 0.5
  correction to counts, using Nrep minus Nburn (including repeated
  states). Check count consistency and return missing for invalid
  tables. The other six jointness formulae, raw frequencies and all
  estimation/MC3 results are unchanged.
- Add independent pseudo-count formula tests for all small integer
  tables, both constant conventions, burn-in and large retained totals.
  Update the mathematical documentation and regenerate reference
  outputs and MYQ plots as part of the release procedure.

- Correct posterior model-mass coverage: report the first rank crossing
  each threshold, eliminate duplicate ranks, and include the final
  cumulative point. The full cumulative probabilities and estimation
  bundles are unchanged apart from the two derived coverage matrices.
- Use measure-specific descriptive jointness bands, retaining the
  historical log LS1/LS2 scales; return true signed infinities,
  distinguish missingness, and use fixed YQ/MYQ heatmap bounds.
- Validate scalar options before use; reject nonfinite controls,
  invalid numerical model types and unrepresentable iteration limits.
- Make automatic plotting independent of verbosity, support singleton
  rankings and use distinct default CLI plot filenames. Correct the
  cumulative posterior mass plot title and include the origin.

## [4.0] - 2026-12-27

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

- Count every MC³ proposal as an iteration, including inadmissible
  empty proposals. Preserve the current state on rejection, maintaining
  symmetric one-bit proposal probabilities and valid frequency accounting.
- Keep failed specifications separate from the valid-model cache, require
  consistent regressor order and finite estimates and weights for all fits,
  and align optional-constant coefficients within each multinomial equation.
- Evaluate the corrected IBIC log determinant via Cholesky factorization,
  checking positive definiteness without inverting the covariance matrix.
- Require a positive replication count and at least one retained iteration.

- Compute posterior coefficient, cut-point and forecast SDs by centered,
  scaled mixtures of standard errors instead of subtracting raw second
  moments. Preserve dispersion at large common offsets and avoid squaring
  otherwise representable standard errors. Conditional moments remain
  undefined for zero inclusion; unconditional moments are zero.
- Calculate lognormal OR means and SDs in the log domain, including the
  exact exclusion mass at one. Fix cancellation near OR zero or one and
  prevent numerical range failures from aborting posterior summarization.
- Align AME rows with candidate regressors when the constant is optional.

- Evaluate exchangeable model priors and conditional size calibration
  in log space, including large candidate sets and sparse priors.
- Correct the reported EBIC effective prior and prior probability plot
  for all model priors; retain the historical EBIC scoring convention.
  Report the implied prior size moments for the uniform-mask prior.
- Use a common estimation sample for all dynamic candidate masks,
  retaining lag history and respecting the requested forecast endpoint.
  Reject interior time-series gaps and preserve one-sided interval bounds.
- Validate scalar and vector prior inclusion probabilities, including
  unnamed or malformed vectors and infeasible nonempty prior means.

- Estimate centering/standardization parameters on the common training
  sample only and apply them unchanged to held-out observations. Accept
  named custom priors against the original regressor names even when
  transformation is enabled; retain the historical transformed names
  when unambiguous and expose the preprocessing parameters.
- Handle dynamic candidate pools consisting solely of dependent-variable lags.
- Construct a labeled, square classification matrix directly from
  actual/predicted counts, avoiding an undefined independence test for
  constant predictions (the `chdtrc domain error` diagnostic).

- Distinguish zero and undefined jointness ratios from signed infinities
  for all seven measures; preserve their historical interior formulae
  and scales. Print the correct sign of each infinity proxy and retain
  missing heatmap cells as missing rather than zero.
  
- Corrected the information-matrix normalisation for IBIC (ibic, numeric
  option 3); retained the previous formula as ibic_legacy (option 5) for
  reproducibility. Other criterion identifiers are unchanged.
- Prior mean, standard deviation and distribution of model size for custom
  individual inclusion probabilities, including the case where the empty
  model is excluded.
- Numerically stable normalization of analytical model probabilities, fixing
  the previous underflow workaround.
- Separate correlations between analytical and numerical model probabilities
  for all distinct models occurring after burn-in and for models in the
  ranking.
- New prob_corr_all and prob_corr_rank entries in the result bundle.
- Memory-efficient execution mode (lean, default), available for all
  supported estimators, with the original fast mode available as an
  alternative.
- Avoided bulk copying of the model cache during post-burn-in selection and
  ranking.
- Poisson point forecasts no longer require unavailable forecast standard
  errors; predictive standard deviations are reported as missing.

### Changed

- BACE 4.0 supersedes the last official release, 3.2; version 3.21
  was an unreleased development version.
- Report exact rank deficiencies explicitly rather than silently dropping
  candidate variables and changing the model search space.
- Move the historical changelog (1.0–3.2) out of the LaTeX manual into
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

- Introduce the script option `fit_error_policy`: default `abort`;
  `exclude_separation` explicitly excludes certified coordinate
  separations in binary and ordered logit/probit; `exclude` also
  excludes other diagnosed fit and scoring failures. Warn when the
  computational support is restricted. No policy treats prediction
  failures as posterior exclusions.
- Return transition counts, distinct failed masks with messages and
  error codes, and post-burn-in failure counts. Distinguish successfully
  fitted specifications from distinct retained states in printed results.

- Retain the output formats of `Post_Results` and `oddsratios`; add
  `log_oddsratios` and `oddsratio_status` with named columns and explicit
  zero, underflow, overflow and log-domain failure diagnostics. Print log
  moments when the ordinary range is exceeded. These diagnostics do not
  restrict the model space or alter posterior weights.
- Keep normalized fitted/forecast means and AMEs; reconstruct historical
  raw forecast fields only for compatibility, with missing values outside
  their numerical range. Retain the existing per-model forecast-SE formula.

- Remove obsolete private sampler state, unused declarations and the
  superseded truncated-prior helper. Keep all existing result-bundle
  fields and the chain unchanged for identical seeds and settings.

- Automate reproducible full example runs, manual figures and output
  excerpts; verify reference fingerprints and the actual release archive.
- Retain the deprecated theta alias with an updated warning.

### Tests

- Add parsing and setup regression tests, including a full-rank candidate
  design with a completely separated ordered-logit response.
- Add initial-model regression checks for all model priors, sparse and
  large masks, all supported estimator/link configurations, bounded
  retry, initial-model printing, dynamic log weights and fast/lean
  forecast agreement.
- Verify the corrected MC³ transition kernel against exact enumeration
  of small nonempty and explicitly restricted model spaces; check
  rejected-state accounting, failure policies, coordinate certificates,
  and identical fast/lean frequencies and transition counts.
- Check central moments at extreme scales, near-equal lognormal moments,
  exclusion masses, and range status codes; reconstruct ordered-logit
  posterior and OLS forecast moments independently from all ranked models
  in small model spaces. Verify XML serialization of OR diagnostics.

- Compare exhaustive small model spaces with independent gretl fits for
  five criteria, four priors and all supported estimator families.
- Stress-test prior calibration up to 1,200 candidates and full MC3 runs
  with 451 candidates; check dynamic sample alignment, held-out forecasts,
  and bundled examples.
- Provide a strict source-regression runner, package smoke check and
  reproducible memory/time benchmark; document the validation scope.

- Test preprocessing against independent training-only transformations
  for static and dynamic fits, including invariance to held-out changes,
  missing complete cases and named custom priors. Test classification
  counts with empty predicted categories.
- Add an optional independent C++ enumeration of all 1,048,575 UK M1
  masks plus a 500,000-iteration BACE comparison (`make test-ukm1`).
- Add a migration appendix documenting substantive differences from
  BACE 3.x and the UK M1 common-sample correction.
- Add independent jointness boundary fixtures and complete print-path
  checks, degenerate rankings, the EBIC zero-gamma limit, and independent
  binary logit/probit and ordered-probit marginal-effect references.
- Compare complete XML result bundles before and after the private-state
  cleanup with identical seeds, checking every key, attribute and value.
