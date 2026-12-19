# Development log

## 2026-12-15 — post-fix chronological validation

Verified historical backtest for engine correction `edb4a65f217af34f2e5dbd513b2aa6c6703d25c5`, completed 2026-12-14: https://github.com/phuhtamaki-maker/UFC-Prediction-Engine/actions/runs/49328096216 (job 151789376112).

Training 5,157 bouts; validation 513; test 948. Standalone test accuracy 61.29%, Brier 0.2311, log loss 0.6544. Validation-only temperature 0.8: test accuracy unchanged, Brier 0.2305, log loss 0.6531. On 937 paired opening-odds bouts, standalone accuracy 61.58% versus market 66.81%. Market blend selected model weight 0 on validation; do not interpret blend performance as independent model improvement. Illustrative calibrated ROI -1.68%; not realized returns. No evidence of 80% accuracy or profitability. No pre-fix matched comparison established in this step.

Next: inspect year-by-year evaluation and run only a necessary forward evaluation after confirming available free execution budget. Compare matched bouts and calibration against market and standalone baseline; avoid tuning on test outcomes. No code or archive changes in this step; no new tests required for this documentation-only commit.

## 2026-12-15 — matched yearly calibration comparison

Committed `df71796cdf816d97b7c80a8d96b1b8ddae700e48`: walk_forward.py now reports uncalibrated metrics alongside existing calibrated metrics for each eligible year, both on all test bouts and the identical opening-odds subset. Reuses one test prediction vector; no training, calibration, threshold or archive changes. Existing report keys retained. Execution and numerical results not yet verified; no additional workflow manually dispatched.

Next: verify the new report fields with a focused regression test, then run forward evaluation only within confirmed free budget. Compare Brier and log loss on identical bouts without selecting years post hoc.

## 2026-12-15 — yearly calibration regression CI

Regression-test commit `1c635e7740cbef344474c4561560a1a9d4205f7b`: Python tests workflow completed successfully, including Run test suite (job 152591080148): https://github.com/phuhtamaki-maker/UFC-Prediction-Engine/actions/runs/49558395240. Individual test count not independently verified. No historical forward evaluation or new accuracy claim yet. No manual workflow dispatch or archive changes.

Next: inspect the forward evaluation entry point and use an existing free execution route if available; otherwise defer execution until free budget is confirmed. Preserve matched annual raw/calibrated and market comparisons.

## 2026-12-17 — duplicate bout audit

Added standalone read-only `audit_bout_duplicates.py` in `622685f98c7507724815fb6be3b82acb5eed5217`. Reports repeated fight IDs and excess rows, missing IDs, and a secondary exact-date/unordered-normalized-name diagnostic. Secondary keys are not deletion keys; date strings are not normalized. No model or archive changes. Actual duplicate counts and script execution are not yet verified. No manual workflow dispatch or paid action.

Next: run a focused synthetic audit test, then `python audit_bout_duplicates.py <historical.csv>` when the existing dataset is accessible on a free route. Investigate conflicting identities before changing preprocessing; resume matched annual validation afterward.

## 2026-12-17 — duplicate audit synthetic regression

Added root-level test_audit_bout_duplicates.py in 770df97e7a159b46790119e8b195267198e599c5. Two focused pytest cases passed locally (2 passed in 0.11s) against a local copy of the audit function: repeated IDs, excess rows, swapped and normalized names, separate dates, missing values and empty input. CLI and historical dataset not tested; no claim about actual duplicates or accuracy. No manual Actions dispatch or paid action; model and archives unchanged.

Next: run the audit against the historical CSV when a free accessible dataset route is available; distinguish conflicting identities before any preprocessing change. If unavailable, prioritize a targeted chronological leakage regression rather than repeating the failed download.

## 2026-12-17 — calendar-day leakage guard

Added focused regression test in 72efa02fd46fea3316c881db65294f68f85dafe6 and changed engine.py in 9cdfb8649aad76ec2cc0c68eafea544f32ab3ab4 to batch snapshots by normalized calendar day while retaining original timestamps for observation dates and deterministic orientation hashes. Same-day results are applied only after all snapshots for that day. This addresses distinct intraday timestamps; mixed timezone parsing is outside this change. Commits confirmed, regression execution not yet verified. No historical accuracy improvement claimed, no manual workflow dispatch, no archive changes or paid action authorized.

Next: execute the focused regression using an existing free route and verify date-only behavior remains unchanged; then resume historical duplicate audit and matched annual evaluation when data is accessible.

## 2026-12-17 — existing annual evaluation and regression discovery

Read existing push-run logs for correction 9cdfb8649aad76ec2cc0c68eafea544f32ab3ab4 without dispatching new jobs. Python tests run 50121722170 (job 154545342313) passed 119 unittest cases, but the new pytest-style standalone regression was not established as executed. Converted it to unittest.TestCase in 7fcb42f99e3124f29ff2f46902fcc14855259df4; execution of that revision pending.

Existing walk-forward run https://github.com/phuhtamaki-maker/UFC-Prediction-Engine/actions/runs/50121722408 (job 154545342570) completed nine years 2018–2026. Calibration improved both Brier and log loss in 2018, 2025, 2026; worsened both in 2020, 2021, 2024; unchanged in 2019, 2022, 2023. Market accuracy exceeded standalone on paired bouts in every year. 2026: 435 bouts, accuracy 64.37% vs market 66.90%, calibrated Brier 0.2284 vs raw 0.2293 and market 0.2090. No matched pre-fix comparison or betting edge established. No archive modifications or manual paid actions.

Next: verify discovery and execution of the converted regression; then investigate a validation-only calibration selection rule without tuning on these test years. Historical duplicate counts remain unverified.

## 2026-12-18 — experimental chronological calibration guard

Added opt-in fit_guarded_temperature in calibration.py (71edbdf71417b619a863a9aa8a9cc4df00228f26). Fits on first two thirds of distinct validation calendar days, confirms improvement in log loss on remaining days, otherwise returns identity. Requires at least 30 bouts per partition; no refit on confirmation data. Existing callers unchanged. This is a conservative experimental rule, not evidence of improvement; historical evaluation years already inspected must not be treated as untouched prospective evidence. No tests executed yet, no manual workflow dispatch or archive changes.

Next: focused synthetic tests for acceptance, rejection and same-day boundaries, then expose matched experimental metrics separately from existing baseline. Reserve future unseen outcomes for confirmation.

## 2026-12-18 — guarded calibration regression coverage

Added root-level unittest cases in 5ef70c2d25da7efd2dfec9669d820b13cea46cb2 for acceptance, rejection, unsorted whole-day partitions and insufficient confirmation size. Tests committed but execution not verified. Existing model callers and archives unchanged; no manual workflow dispatch or paid action. Synthetic cases establish intended behavior only, not historical improvement.

Next: verify focused test execution, then add separately labeled matched experimental metrics to walk-forward evaluation without changing the baseline or selecting on test outcomes.


## 2026-12-18 — calibration CI discovery correction

Existing push run 50213344165 passed 119 tests, but logs show discovery restricted to tests/ and no guarded calibration cases. Copied the four existing regressions into tests/ in 1762bc1bf8e322dff237ba31b14d7a7a98677477; root copy retained to avoid deleting an existing entry point. New execution not yet verified. No model or archive changes, no manual workflow dispatch or paid action.

Next: verify the four named cases in the next existing CI run, then add matched experimental walk-forward metrics.

## 2026-12-18 — matched guarded calibration reporting

Verified all four guarded calibration regressions passed in existing CI run https://github.com/phuhtamaki-maker/UFC-Prediction-Engine/actions/runs/50236019861 (job 154937103920); 123 tests passed total. Added separately labeled experimental guarded temperature and metrics on all test bouts and identical opening-odds subset in walk_forward.py, commit e3797542a5a7b4e86d426b35fa5ec147a079af5d. Uses previous-year validation only and reuses raw test predictions. Baseline, confidence and ROI outputs unchanged. New integration not yet executed or numerically verified. No archive changes or manual workflow dispatch; no paid action authorized.

Next: verify matched experimental report fields with focused regression or existing CI; evaluate only via confirmed free route. Previously inspected years remain exploratory; reserve future unseen outcomes for confirmation.


## 2026-12-18 — guarded calibration historical results

Verified existing push evaluation for e3797542a5a7b4e86d426b35fa5ec147a079af5d: https://github.com/phuhtamaki-maker/UFC-Prediction-Engine/actions/runs/50261399126 (job 155020682616). Nine years, 4,387 test bouts. Guarded calibration improved Brier and log loss versus baseline in 2020 (0.2395→0.2381; 0.6719→0.6689) and 2021 (0.2417→0.2406; 0.6765→0.6741), identical in seven other years. 2026 remains 64.37% accuracy, Brier 0.2284, log loss 0.6486. No evidence of increased winner accuracy or prospective betting edge; these years were previously inspected. Keep guarded method experimental, no production switch. No manual dispatch, archive changes or paid action.

Next: freeze the experimental rule for prospective comparison; prioritize historical duplicate audit through the existing evaluation data-loading route, without deleting rows or changing production predictions. Do not rerun this calibration comparison unchanged.


## 2026-12-18 — raw duplicate audit integration

Committed c2f6e5c2ed67bc7d6b1205ea69851e2408e00f51: walk_forward.py reports raw_duplicate_audit before feature preparation, using the existing read-only audit and existing historical data-loading route. Missing required date/name columns are explicitly reported rather than silently interpreted as zero duplicates. No rows removed, model rules or archives changed. Integration execution and actual duplicate counts not yet verified; no manual workflow dispatch or paid action.

Next: inspect the existing push evaluation for raw_duplicate_audit; if duplicates are present, distinguish conflicting identities before any preprocessing changes. Keep guarded calibration frozen for prospective comparison.

## 2026-12-18 — historical duplicate audit verified

Existing push evaluation https://github.com/phuhtamaki-maker/UFC-Prediction-Engine/actions/runs/50291485917 (job 155122475633) succeeded. Raw audit: 6,743 rows, zero missing fight IDs or date/name fields, zero repeated fight IDs and zero repeated exact-date/unordered-normalized-name keys; zero excess rows under either key. This does not exclude aliases, date-format differences or other data-quality defects. No deduplication warranted on these findings. No model or archive changes, no manual dispatch or paid action.

Next: inspect outcome-label and date validity checks in existing preprocessing; add a targeted read-only diagnostic only for gaps not already covered. Keep guarded calibration frozen for prospective comparison.

## 2026-12-18 — raw date and outcome validity audit

Committed 1bbfaef2002571de7639df3a7d182e20c92db2c0: walk_forward.py now reports invalid or missing parsed dates, non-decisive or unrecognized outcome pairs, their overlap, and counts by normalized outcome pair. Mirrors existing preprocessing date parsing and W/L normalization; read-only diagnostic, not independent verification of historical truth. No production model or archive changes. Execution and counts not yet verified; no manual workflow dispatch or paid action.

Next: inspect the existing push evaluation for raw_validity_audit; distinguish legitimate draws/no contests from malformed labels and reconcile exclusions before proposing preprocessing changes. Keep guarded calibration frozen.

## 2026-12-18 — historical date and outcome audit verified

Existing push evaluation https://github.com/phuhtamaki-maker/UFC-Prediction-Engine/actions/runs/50321006803 (job 155223577874) succeeded. All 6,743 raw rows have parseable dates. Outcome pairs: W/L 3,816; L/W 2,802; NC/NC 75; D/D 50. All 125 non-decisive rows are recognized no-contest or draw labels; no unrecognized pairs. The remaining 6,618 decisive rows reconcile exactly with the previously reported chronological split (5,157 + 513 + 948), although matching counts alone do not prove row-level identity. No evidence here warrants changing outcome filtering. Parseability and label consistency do not establish historical truth or pre-fight availability. No new workflow dispatch, model or archive changes, or paid action.

Next: inspect pre-fight feature availability and identify a targeted leakage regression for a genuinely uncovered gap; keep guarded calibration frozen for prospective comparison. Do not repeat the completed raw validity audit unchanged.

## 2026-12-18 — target-bout leakage regression

Inspected engine.py, skill_features.py and data_quality.py. Added focused unittest in tests/test_target_bout_leakage.py, commit 242941f306015cc00bb3542b9821fc9dfe0f862e. Changes synthetic target-bout outcome, finish and statistics while asserting all baseline and experimental feature snapshots through the target remain identical; checks that later Elo and striking features do respond. Commit verified, test execution pending. This tests outcome/statistics isolation, not historical availability of physical measurements or opening odds. No production model or archive changes, no manual workflow dispatch or paid action.

Next: verify this named regression in existing CI, then inspect source provenance of age, reach and height before claiming point-in-time availability. Keep guarded calibration frozen.


## 2026-12-18 — target-bout regression verified

Existing push CI for 242941f306015cc00bb3542b9821fc9dfe0f862e succeeded: https://github.com/phuhtamaki-maker/UFC-Prediction-Engine/actions/runs/50354759742 (job 155341055834). Named test_target_outcome_and_stats_do_not_change_target_features passed; 124 tests passed total. Engine reads age, reach and height directly from bout rows; data_quality.py provides range/missing-value handling, not source timestamp verification. Historical point-in-time provenance remains unverified. No new test dispatch, production changes, archive changes or paid action.

Next: inspect historical CSV construction/source documentation for measurement timestamps and age-at-bout derivation; if provenance is unavailable, design a separately labeled measurement-free sensitivity comparison on matched chronological splits without changing production predictions. Keep guarded calibration frozen.

## 2026-12-18 — measurement-free sensitivity comparison

Source package documentation (https://github.com/nlbair/ufcdata-py) identifies fighter attributes and source sites but does not establish historical measurement timestamps or age derivation in the inspected documentation. Added separately labeled experimental measurement-free raw and calibrated metrics in walk_forward.py, commit 27e63e0a4897edc033e682c46cd69be3e2cdc47b. Refits using the existing training function excluding age_diff, reach_diff and height_diff; fits temperature on the same previous-year validation bouts and reports identical test and opening-odds subsets. Baseline, guarded calibration, production predictions and archives unchanged. Execution and numerical results not yet verified; no manual workflow dispatch or paid action. This sensitivity comparison cannot establish provenance or prospective improvement.

Next: inspect existing push evaluation for the new metrics and matched counts; compare raw and calibrated Brier/log loss and accuracy without choosing a production model on previously inspected years. Seek source codebook evidence for age derivation if available.


## 2026-12-18 — measurement sensitivity verified and age provenance

Existing push evaluation https://github.com/phuhtamaki-maker/UFC-Prediction-Engine/actions/runs/50376864220 (job 155418048593) succeeded. Across 2018–2026 (4,387 bouts), measurement-free accuracy was lower in eight of nine years (higher only in 2019); both raw and calibrated Brier and log loss were worse in every year versus their respective baselines. All annual test and opening-odds subset counts matched. In 2026 (435 bouts), calibrated baseline vs measurement-free: accuracy 64.37% vs 60.46%, Brier 0.2284 vs 0.2365, log loss 0.6486 vs 0.6657. These are exploratory historical results, not proof of prospective improvement or of measurement provenance.

The actual dataset source METHODS.md (https://github.com/nlbair/ufc-data/blob/main/METHODS.md) documents age calculated from birth date and event date; birth dates and build code are not published. Height/reach originate from UFCStats but historical observation timestamps remain unverified. README documents coverage ending 2026-10-10, not the full calendar year. Keep production unchanged; no manual dispatch, archive changes or paid action.

Next: add an experimental age-retained, height/reach-excluded matched sensitivity variant, since age has documented event-date derivation. Do not select production settings using already inspected years; preserve guarded calibration for prospective evaluation.


## 2026-12-19 — age-retained sensitivity comparison

Committed 59010ffd6d7519dbd49d6ca36605f9c18ee41804: walk_forward.py adds an experimental refit retaining age_diff while excluding height_diff and reach_diff, with previous-year temperature fitting and matched raw/calibrated metrics on all test bouts and opening-odds subsets. Existing baseline and measurement-free comparison unchanged. Execution and numerical results pending; no manual dispatch, archive changes or paid action. Age derivation is documented but historical source snapshots remain unverified.

Next: inspect existing push evaluation for matched counts and metrics across all three variants; do not select production settings using previously inspected years.


## 2026-12-19 — age-retained sensitivity verified

Existing push evaluation https://github.com/phuhtamaki-maker/UFC-Prediction-Engine/actions/runs/50397798214 (job 155492164038) succeeded. All nine annual full-test counts match across the three variants (4,387 bouts). Age-retained calibrated accuracy exceeded baseline in four years and was lower in five; Brier improved in five, tied in one (reported precision), worsened in three; log loss improved in five and worsened in four. Age-retained outperformed measurement-free on all three metrics in every year. In 2026 (435 bouts), baseline / age-retained / measurement-free accuracy: 64.37% / 63.68% / 60.46%; Brier 0.2284 / 0.2282 / 0.2365; log loss 0.6486 / 0.6482 / 0.6657. These are exploratory historical results, not prospective evidence. Keep production unchanged and freeze age-retained variant as a candidate for future unseen evaluation. Historical measurement timestamps remain unverified. No manual dispatch, archive changes or paid action.

Next: inspect existing prospective prediction and scoring paths for a safe way to record candidate probabilities before outcomes, without altering production selections or existing archives; avoid repeating completed historical comparisons.


## 2026-12-19 — opt-in prospective candidate

Committed 7e55819505f44f5edec983199074eeff5cd3c775: predict.run_predictions accepts keyword-only experimental=False; opt-in adds separately labeled age-retained probabilities and temperature using the same training/validation split and excluding height/reach. Default output and existing freeze/scoring paths unchanged. No prospective archive created yet; execution unverified. No manual dispatch or paid action.

Next: add focused regression for default output invariance and candidate probability validity, then integrate opt-in into a separate pre-cutoff snapshot with hash provenance and matched scoring. Do not overwrite existing archives.


## 2026-12-19 — prospective candidate regression

Committed 22083b3193903bed0be0dd3e31a9bb6f209e7375: tests/test_prospective_candidate.py checks opt-in baseline invariance, candidate schema, finite complementary probabilities, positive temperature and invariance to upcoming height/reach changes on synthetic short and longer histories. Execution not yet verified. No production or archive changes, no manual dispatch or paid action.

Next: verify the named regression in existing CI, then inspect separate pre-cutoff snapshot integration and hash provenance without overwriting existing archives.


## 2026-12-19 — prospective regression fixture correction

Existing push CI https://github.com/phuhtamaki-maker/UFC-Prediction-Engine/actions/runs/50428629412 (job 155596298006) ran 125 tests with one error: the short-history subcase supplied only 11 bouts, below the existing 20-bout training minimum. Corrected the synthetic cutoff to 2022-12-01 (24 prior bouts, still uncalibrated) and explicitly asserted calibration status for both short and long histories in 9cf50d96afb41315afd22a974bacd33c8ec91587. Production minimum and model code unchanged; corrected execution pending. No archive changes, manual dispatch or paid action.

Next: verify corrected named regression in existing CI before integrating separate pre-cutoff candidate snapshots.


## 2026-12-19 — chronological calibration fixture repair

Inspected predict.py calibration gate (20 training, 30 validation bouts, two training classes). The previous 14-day fixture cannot supply 30 bouts in a 365-day window. Changed spacing to 10 days and card dates to 2022-09-01 and 2024-01-01 in 18ed11a6cacb3be232e4ec29a20cba4acf268381; corrected count comment in c9817cb7aad6cc9e40e6d8f6e837415e3d0caa86. Expected raw fixture counts: 25 short-history bouts, 37 training and 36 validation bouts for long case. Existing calibration assertions retained. Production code and archives unchanged. Execution pending; no manual dispatch or paid action.

Next: verify named regression in existing CI before integrating separate pre-cutoff candidate snapshots.


## 2026-12-19 — prospective candidate regression verified

Existing push CI for 18ed11a6cacb3be232e4ec29a20cba4acf268381 succeeded: https://github.com/phuhtamaki-maker/UFC-Prediction-Engine/actions/runs/50457043830 (job 155687852592). Named test_candidate_is_opt_in_and_preserves_baseline passed; 125 tests passed total. Synthetic regression confirms intended opt-in behavior, not prospective accuracy. No production or archive changes, manual dispatch or paid action.

Next: implement a separate pre-cutoff candidate snapshot with immutable creation, input/model provenance and matched scoring; preserve existing production archive schema and defaults.


## 2026-12-19 — separate prospective snapshot

Committed 30c238eb0173f2561617403ff62702e65a2eca8e: freeze_candidate.py adds an opt-in single-card paired baseline/candidate snapshot with exclusive directory and file creation, cutoff checks before and after prediction, hashes of exact input bytes and output, and GitHub run/commit metadata. No production archive path or default changed. Local timestamps are not independent proof; partial directories must not be reused. No snapshot generated or tests executed yet; no manual dispatch or paid action.

Next: focused regression for cutoff rejection, duplicate rejection, hash verification and refusal to overwrite; then matched scoring and server-timestamped workflow integration. Do not treat this implementation as prospective evidence yet.


## 2026-12-19 — paired snapshot contract regression

Committed 2a295512dc038a30456d9cb38f1bca7e3b071a11: tests/test_candidate_snapshot.py covers expired cutoff rejection before prediction, opt-in invocation, exact input/output hashes, manifest round-trip, exclusive creation and reversed normalized duplicate rejection. Uses mocked forecasts to isolate snapshot behavior; execution pending, not evidence of prospective accuracy or server timestamp validity. No production or archive changes, manual dispatch or paid action.

Next: verify the named test in existing CI, then implement matched scoring with strict manifest/hash and outcome identity checks. Review missing/identical names and same-day history safeguards before enabling server-timestamped workflow.
