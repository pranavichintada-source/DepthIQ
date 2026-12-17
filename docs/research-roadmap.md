# Research roadmap

[Back to README](../README.md)

## Next research question

**Can we identify market conditions in advance that indicate when retries become preferable to fixed splitting?**

The observed variation in execution performance motivates an investigation into whether information available at order arrival can support a systematic execution decision.

### Completed sizing experiment

The [matched replay](results.md#matched-order-sizing-experiment) compared six order sizes relative to displayed depth with a fixed 1,000-share control. All nine dates informed the design. An adaptive decision rule still needs a separate evaluation.

### Candidate predictive features

| Feature | Research motivation |
| --- | --- |
| Bid–ask spread | Measures the immediate cost of crossing the market |
| Displayed ask depth | Measures visible sell-side liquidity |
| Order-size-to-depth ratio | Measures order size relative to available liquidity |
| Quote update frequency | Measures recent order-book activity |
| Order-book imbalance | Measures the relative distribution of displayed bid and ask quantities |
| Short-term volatility | Measures recent price variability |

Only information available at or before the order's arrival would be eligible for prediction.

The simulated depth haircut is an experimental assumption and would be excluded from the predictors.

### Proposed decision rule

Choose a completion target and an unfilled-share penalty before evaluation.

Among policies expected to meet the completion target, select the policy with the lowest estimated all-order cost.

If neither strategy meets the target, apply a predefined fallback and report how frequently it is required.

### Proposed validation

1. Treat all nine observed dates for both stocks as development data for the new rule.
2. Freeze model features, thresholds and evaluation criteria.
3. Evaluate on unseen GOOG trading dates.
4. Evaluate on unseen MSFT dates. Reserve a stock excluded from development for a separate test of cross-instrument generalization.
5. Compare the proposed rule against always retrying and always splitting on identical order windows.
6. Report completion, mean remaining shares, P95 execution time, all-order cost and fallback frequency by session and order size.

Predictive performance remains unmeasured.

## Further research

- [x] Implement historical order-book replay.
- [x] Implement five execution policies.
- [x] Match retry opportunities across policies.
- [x] Introduce execution latency and liquidity stress tests.
- [x] Implement all-order cost sensitivity analysis.
- [x] Complete nine GOOG trading sessions.
- [x] Complete 100-share and 1,000-share baseline experiments.
- [x] Estimate paired confidence intervals for the effect of reduced depth.
- [x] Generate research visualizations.
- [ ] Estimate direct paired confidence intervals for completion and cost.
- [ ] Audit sensitivity to liquidity replenishment.
- [x] Replicate the fixed-policy comparison on nine MSFT sessions.
- [x] Compare GOOG and MSFT liquidity at matched times.
- [x] Test order sizes relative to displayed depth at arrival.
- [ ] Develop a completion-constrained execution decision rule.
- [ ] Evaluate predictive performance on unseen sessions.
- [ ] Validate simulated fills against matched execution records.
