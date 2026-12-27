Example scripts (together with datasets as *.gdt
files and results as *.txt files):

1. BACE_sample.inp - simple example which consists
of NELS dataset used in:
R. Carter Hill, William E. Griffiths, Guay C. Lim (2017),
"Principles of Econometrics", Wiley, 5 edition.
This dataset concerns a longitudinal study on eighth-grade
students in USA and - thanks to Lee Adkins' work - is
available at: http://www.learneconometrics.com/gretl/index.html.
The script estimates an ordered probit model for psechoice
with default analysis settings and modified Yule's Q jointness.

2. FLS_41t72.inp - replication of classical paper by
Carmen Fernández, Eduardo Ley, Mark J.F. Steel (2001),
"Model Uncertainty in Cross-Country Growth Regressions",
Journal of Applied Econometrics, Vol. 16, No. 5, pp. 563-576
(original data and results can be found at:
http://qed.econ.queensu.ca/jae/2001-v16.5/fernandez-ley-steel).

We run BACE analysis with the following non-default parameters:
  a. number of Monte Carlo draws: 3000000
  b. percentage of burn-in draws: 33
  c. number of top-ranked models: 20
  d. jointness analysis as modified Yule's Q measure
  e. BIC and a binomial prior with expected model size 7

3. UK_Inflation_1875-1991.inp - example revisiting the
analysis published in: Marcin Błażejowski, Paweł Kufel,
Jacek Kwiatkowski (2020), "Model simplification and variable
selection: A replication of the UK inflation model by Hendry
(2001). Journal of Applied Econometrics 35: 645–652.

4. UKM1.inp - UK M1 model by David F. Hendry in the version
published in Krolzig, Hans-Martin, David F. Hendry (2001),
"Computer automation of general-to-specific model selection
procedures", Journal of Economic Dynamics and Control 25.
The historical BACE 3.x output closely resembled results published in
Błażejowski, Marcin, Jacek Kwiatkowski, Paweł Kufel (2020),
"BACE and BMA Variable Selection and Forecasting for
UK Money Demand and Inflation with Gretl" Econometrics 8, 2(21),
DOI: 10.3390/econometrics8020021.
BACE 4.0 uses a common estimation sample; see the migration
appendix of BACE.pdf for the effect on model comparison.

5. interval.inp - interval regression based on Verbeek's
"willingness to pay" example (wtp.gdt from the gretl data collection).

6. tobit.inp - tobit regression example for measure of academic
aptitude based on example available at:
https://stats.oarc.ucla.edu/r/dae/tobit-models/

7. logit.inp - binary logit example, where we set
'binary_threshold' parameter to 0.6 (instead of default 0.5).
The script also compares MYQ and DW1 on one MC3 run, then
estimates a second model with individual prior inclusion
probabilities from 0.1 to 0.9.

8. priorIP.inp - simple example how to set individual
Prior Inclusion Probabilities for variables under consideration
(greene9_1.gdt from the gretl data collection).

The reference outputs are generated with fixed random seeds using
the full iteration counts. Version and checksums are recorded in
release_examples.json. The reference runs illustrate the package;
Monte Carlo precision should be assessed for each application.
