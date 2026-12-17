# Research roadmap

[Back to README](../README.md)

## Next research question

**Can we identify market conditions in advance that indicate when retries become preferable to fixed splitting?**

The observed variation in execution performance motivates an investigation into whether information available at order arrival can support a systematic execution decision.

### Proposed order sizing experiment

How much of the difference between stocks persists when orders represent the same fraction of displayed depth?

For each arrival, sum the shares displayed across the first ten ask levels. Test buy orders equal to **25%, 50%, 100%, 150%, 200% and 300%** of that quantity. Keep each order size fixed across policies and depth settings so that halving usable depth changes only the shares available to the simulator.

Compare completion, average remaining shares as a fraction of the order, P95 completion time and all-order cost by stock, date and ratio. Use only the arrival snapshot to size orders. The observation at +50 ms is available later and serves only as a diagnostic.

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
- [ ] Test order sizes relative to displayed depth at arrival.
- [ ] Develop a completion-constrained execution decision rule.
- [ ] Evaluate predictive performance on unseen sessions.
- [ ] Validate simulated fills against matched execution records.
