# Development log

## 2026-12-15 — post-fix chronological validation

Verified historical backtest for engine correction `edb4a65f217af34f2e5dbd513b2aa6c6703d25c5`, completed 2026-12-14: https://github.com/phuhtamaki-maker/UFC-Prediction-Engine/actions/runs/49328096216 (job 151789376112).

Training 5,157 bouts; validation 513; test 948. Standalone test accuracy 61.29%, Brier 0.2311, log loss 0.6544. Validation-only temperature 0.8: test accuracy unchanged, Brier 0.2305, log loss 0.6531. On 937 paired opening-odds bouts, standalone accuracy 61.58% versus market 66.81%. Market blend selected model weight 0 on validation; do not interpret blend performance as independent model improvement. Illustrative calibrated ROI -1.68%; not realized returns. No evidence of 80% accuracy or profitability. No pre-fix matched comparison established in this step.

Next: inspect year-by-year evaluation and run only a necessary forward evaluation after confirming available free execution budget. Compare matched bouts and calibration against market and standalone baseline; avoid tuning on test outcomes. No code or archive changes in this step; no new tests required for this documentation-only commit.
