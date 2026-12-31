# BACE 4.01 release verification

This is a release checklist, not a declaration that all checks have
already passed. Use the actual supported gretl (minimum 2026a) and
gnuplot. The reference runner uses one OMP and OpenBLAS thread.

## Automated

1. Confirm BACE.spec version/date and the matching README, manual title
   and CHANGELOG. If the actual release date changes, adjust the spec
   and changelog together before rebuilding the GFN.
2. Run make test GRETLCLI="$(command -v gretlcli)".
   For comparison with the MYQ-corrected BACE 4.01 source tree
   (before the stabilization patch):
   python3 tests/compare_stabilization.py --baseline /path/to/4.01-myq/trunk --gretl "$(command -v gretlcli)" --full
   python3 tests/plot_stabilization.py --gretl "$(command -v gretlcli)"
   The comparison verifies the exact estimation bundles except the two
   coverage matrices, which are checked by an independent count oracle.
   Both use a version-query-only gnuplot stub for .plt output;
   neither certifies rendered PNGs. The historical compare_myq.py
   compares the pre-stabilization 4.01 source with 4.0 only.
3. Run make release-examples GRETLCLI="$(command -v gretlcli)".
   The source patch intentionally excludes binary and simulation artifacts:
   this step refreshes the reference logs, generated TeX, PNGs and
   release_examples.json after the new GFN is built.
   Allow the full 3M FLS, 1M inflation and 500k UK M1 runs to complete.
   On failure inspect *.failed.log; do not publish partial outputs.
4. Run make GRETLCLI="$(command -v gretlcli)" (regenerates PDF/GFN/ZIP).
5. Run make release-check GRETLCLI="$(command -v gretlcli)" to check
   exact file fingerprints, the ZIP and the real GFN smoke test.
   make test-ukm1 is an optional additional exact-reference check;
   the source target was already tested during Stage VI.
6. Review svn status and svn diff --summarize: add the new tracked
   generated files doc/Example_results.tex, doc/Example_output.tex
   and examples/release_examples.json. Include updated example logs,
   PNG figures, generated doc/BACE.pdf, BACE.gfn, BACE.xml,
   BACE.zip in the release commit. Do not commit transient logs,
   Python caches, TeX auxiliaries or a patch file.

## Interactive GUI / visual checks (maintainer)

Install the fresh local BACE.zip in a test gretl user profile; avoid
accidentally testing a previous installed version. Open the NELS example
data and invoke BACE from the local function-package menu.

- Verify the banner shows BACE 4.01; the GUI offers fast/lean, all five
  BIC choices (including IBIC_LEGACY), the seven jointness variants
  and their None switch; lean and HBIC are defaults.
- Run ordered probit with MYQ enabled. Check printed settings, MC3
  accounting, PIPs, AMEs and the labeled classification matrix.
  With the same seed and settings, compare CLI results.
- Run binary logit with the birthweight dataset and enable plotting.
  Inspect prior/size plots, ranked inclusion and jointness heatmaps:
  undefined jointness cells must not be interpreted as zero.
- Trigger a controlled invalid configuration (e.g. linearly dependent
  regressors). Confirm an informative error and no purported results.
- Open the example reference figures in the PDF, especially the UK M1
  forecast and custom-prior plots. Check that the generated excerpts,
  table and version-history appendix are present and readable.
- Optionally save a fresh GUI screenshot to
  doc/PNG/BACE_main_window_4.0.png; rebuild and verify the PDF/ZIP
  afterward. The manual does not present the old 3.21 screenshot as 4.0.
- Install/open the built archive on other supported platforms if
  available; record actual gretl version and platform rather than
  claiming untested cross-platform verification.

After these checks, commit and tag the actual release in SVN. Upload
to the gretl package server only after the maintainer's final review.
