# Deadline-Constrained Trade Execution

**When is finishing a buy order worth paying more?**

This Python simulator replays historical Nasdaq order books to compare buying immediately with retries against splitting an order into fixed batches. It measures how often each strategy finishes by a deadline, how long it takes and what it costs when some shares remain unfilled.

## Key findings

- **Completion.** Across nine 2026 GOOG sessions, retries completed 0.04–1.92 percentage points more 1,000-share orders than splitting at full displayed depth. When the simulator allowed only half the displayed shares, the advantage rose to **10.25–22.74 percentage points**.

- **Cost.** At full depth, fixed splitting had lower estimated all-order cost on every date at every tested penalty. At half depth on December 4, retries completed **532 more orders**. Splitting cost less at a 5 bp penalty, while retries cost less at 20 bps.

- **Order size.** At full depth, both strategies completed all **19,964 simulated 100-share orders**. Splitting had lower mean cost on all nine dates.

- **Experimental control.** In a separate 2012 GOOG replay, immediate buying with retries and depth-first execution finished just one order apart when given the same number of attempts.

## Quick start

Requires **Python 3.10 or newer**. The demo and tests use the standard library and run without market data.

```bash
python execution.py --demo
python -m unittest -v
```

## Research visualization

![GOOG execution analysis](figures/goog-execution.png)

*Figure 1. Completion sensitivity and estimated execution costs across nine GOOG trading sessions. The left panel shows the change in completion advantage with 95% confidence intervals. The right panel shows cost differences under four unfilled-share penalties.*

## Experimental design

The main comparison uses the following parameters.

| Parameter | Specification |
| --- | --- |
| Primary instrument | Alphabet Inc. Class C (GOOG) |
| Exchange | Nasdaq |
| Dataset | Nasdaq TotalView-ITCH |
| Schema | MBP-10 |
| Primary order size | 1,000 shares |
| Secondary order size | 100 shares |
| Execution deadline | 10 seconds |
| Baseline modeled delay | 50 ms |
| Extended modeled delay | 250 ms |
| Usable displayed depth | 100% and 50% |
| Unfilled-share penalties | 0, 5, 20 and 35 bps |
| Confidence level | 95% |
| Bootstrap block length | 5 minutes |

Each strategy faces the same starting times, order sizes and deadlines within a session.

The simulator also replays 100-share orders at full depth to measure how order size affects the trade-off.

### Execution policies

| Policy | Execution rule |
| --- | --- |
| Immediate buy with retries (`buy_now_retries`) | Request all remaining shares at each of three scheduled attempts. |
| Fixed split (`split`) | Request roughly one-third of the original size on each of the first two attempts, then request the entire remainder at the deadline. |
| Buy now (`buy_now`) | Request the full order once after the modeled delay. |
| Wait for spread (`wait_for_spread`) | Attempt the full order when the spread first meets the threshold, allowing for delay, or at the deadline. |
| Depth-first (`depth_first`) | Cap the first request at the usable depth visible at arrival, then retry the remainder. |

With the baseline settings, retries and fixed splitting can execute at **0.050, 5.025 and 10.000 seconds** after arrival.

Keeping the schedule identical isolates the effect of how much each policy requests.

### Execution model

At each attempt, the simulator uses the latest visible quote and buys across up to ten price levels, starting at the lowest ask.

- **Full depth:** All displayed shares are available to the simulator.
- **Half depth:** Usable shares at each price level are limited to 50% of displayed quantity, rounded down.

The half-depth setting is a stress scenario that changes the simulator's assumptions about accessible liquidity.

## GOOG replay results

### Completion and market depth

The 2026 pilot covers November 23, 24, 25 and 27. November 27 was an early close.

The five sessions from November 30 through December 4 form the designated forward evaluation period. These sessions were replayed using historical data and fixed experimental settings.

| Evaluation period | Sessions | Matched order windows |
| --- | ---: | ---: |
| Pilot | 4 | 8,273 |
| Forward evaluation | 5 | 11,691 |
| **Total** | **9** | **19,964** |

The **completion gap** is the percentage of orders completed with retries minus the percentage completed with fixed splitting.

The **change in advantage** is the half-depth completion gap minus the full-depth completion gap.

All gaps and intervals below are expressed in percentage points (pp). Calculations use the original counts before rounding.

| GOOG session | Windows | Full gap | Half gap | Change | 95% interval for change |
| --- | ---: | ---: | ---: | ---: | ---: |
| Nov 23 | 2,338 | +0.51 | +11.98 | +11.46 | +9.53 to +13.39 |
| Nov 24 | 2,338 | +0.34 | +14.59 | +14.24 | +12.44 to +16.16 |
| Nov 25 | 2,339 | +1.15 | +14.66 | +13.51 | +11.34 to +15.64 |
| Nov 27 | 1,258 | +0.48 | +10.25 | +9.78 | +7.23 to +12.62 |
| Nov 30 | 2,338 | +0.21 | +10.82 | +10.61 | +9.07 to +12.11 |
| Dec 1 | 2,338 | +0.21 | +12.15 | +11.93 | +9.88 to +14.07 |
| Dec 2 | 2,338 | +0.04 | +11.25 | +11.21 | +9.53 to +12.88 |
| Dec 3 | 2,338 | +0.81 | +21.90 | +21.09 | +18.86 to +23.18 |
| Dec 4 | 2,339 | +1.92 | +22.74 | +20.82 | +18.50 to +23.08 |

<details>
<summary><strong>View completed 1,000-share orders by strategy and depth</strong></summary>

| Date | Windows | Retries 100% | Split 100% | Retries 50% | Split 50% |
| --- | ---: | ---: | ---: | ---: | ---: |
| Nov 23 | 2,338 | 2,337 | 2,325 | 2,206 | 1,926 |
| Nov 24 | 2,338 | 2,337 | 2,329 | 2,192 | 1,851 |
| Nov 25 | 2,339 | 2,333 | 2,306 | 2,044 | 1,701 |
| Nov 27 | 1,258 | 1,258 | 1,252 | 1,148 | 1,019 |
| Nov 30 | 2,338 | 2,338 | 2,333 | 2,244 | 1,991 |
| Dec 1 | 2,338 | 2,338 | 2,333 | 2,148 | 1,864 |
| Dec 2 | 2,338 | 2,338 | 2,337 | 2,256 | 1,993 |
| Dec 3 | 2,338 | 2,336 | 2,317 | 1,891 | 1,379 |
| Dec 4 | 2,339 | 2,334 | 2,289 | 1,256 | 724 |

</details>

### Paired effect of reducing usable depth

Halving usable depth widened the completion gap on **all nine dates**.

During the five evaluation sessions, the increase ranged from **10.61 pp on November 30** to **21.09 pp on December 3**. December 4 had the largest half-depth completion gap, at 22.74 pp.

The comparison matches each 1,000-share order window across both strategies and both depth settings.

The paired analysis uses an intraday block bootstrap that resamples five-minute blocks within each session, preserving dependence among nearby observations.

All nine 95% confidence intervals for the change lie above zero.

These intervals describe uncertainty within individual sessions. Variation across future dates and stocks remains an open research question.

### All-order cost sensitivity

The simulator values shares left over at the deadline using the best displayed ask, plus a penalty per unfilled share.

Changing the penalty leaves simulated fills fixed.

One basis point (bp) equals 0.01% of the reference price.

At full depth, fixed splitting had lower estimated all-order cost for 1,000-share orders on all nine dates at all four penalties.

At half depth, the preferred strategy depended on the penalty.

| Penalty | Sessions favoring retries | Sessions favoring splitting |
| --- | ---: | ---: |
| 0 bps | 0 | 9 |
| 5 bps | 0 | 9 |
| 20 bps | 2 | 7 |
| 35 bps | 4 | 5 |

The following table reports **mean all-order cost of retries minus mean all-order cost of splitting** at half depth, in basis points.

- **Positive values** favor fixed splitting.
- **Negative values** favor immediate buying with retries.

| Session | 0 bp | 5 bp | 20 bp | 35 bp |
| --- | ---: | ---: | ---: | ---: |
| Nov 23 | +0.639 | +0.580 | +0.403 | +0.226 |
| Nov 24 | +0.618 | +0.548 | +0.340 | +0.132 |
| Nov 25 | +0.530 | +0.443 | +0.181 | -0.081 |
| Nov 27 | +0.726 | +0.666 | +0.486 | +0.307 |
| Nov 30 | +0.488 | +0.435 | +0.274 | +0.113 |
| Dec 1 | +0.469 | +0.399 | +0.190 | -0.019 |
| Dec 2 | +0.556 | +0.504 | +0.349 | +0.195 |
| Dec 3 | +0.389 | +0.254 | -0.150 | -0.553 |
| Dec 4 | +0.406 | +0.157 | -0.591 | -1.340 |

### Selected session analysis

#### November 30, 2026

On the first evaluation day, retries completed **253 more orders** at half depth.

Fixed splitting retained a lower estimated cost across all four penalties, including a 0.113 bps advantage at the highest penalty.

#### December 4, 2026

December 4 produced the largest half-depth completion gap in the nine-session sample.

| Metric | Immediate retries | Fixed splitting |
| --- | ---: | ---: |
| Completed orders | 1,256 | 724 |
| Total order windows | 2,339 | 2,339 |
| Mean unfilled shares | 76.788 | 126.681 |
| P95 completion time | 10.000 s | 10.000 s |
| All-order cost at 0 bps | 3.091 | 2.684 |
| All-order cost at 5 bps | 3.475 | 3.318 |
| All-order cost at 20 bps | 4.626 | 5.218 |
| All-order cost at 35 bps | 5.778 | 7.118 |

Retries completed **532 additional orders** and left approximately 50 fewer shares unfilled per order on average.

The smaller remaining quantity made retries less sensitive to the penalty. Increasing the penalty from 5 to 20 bps moved the cost difference from +0.157 to −0.591 bps.

The same simulated executions produced both cost rankings.

### What changed for 100-share orders?

At full depth, both strategies completed all **19,964 simulated 100-share orders** across the nine 2026 sessions.

No shares remained to penalize. Fixed splitting saved **0.041–0.238 bps** in mean cost, depending on the session.

<details>
<summary><strong>View 100-share completion counts and mean costs</strong></summary>

| Session | Completed by each policy | Retries (bps) | Split (bps) | Split savings (bps) |
| --- | ---: | ---: | ---: | ---: |
| Nov 23 | 2,338 / 2,338 | 1.248 | 1.052 | 0.196 |
| Nov 24 | 2,338 / 2,338 | 1.261 | 1.121 | 0.140 |
| Nov 25 | 2,339 / 2,339 | 1.326 | 1.195 | 0.132 |
| Nov 27 | 1,258 / 1,258 | 1.100 | 0.861 | 0.238 |
| Nov 30 | 2,338 / 2,338 | 1.027 | 0.986 | 0.041 |
| Dec 1 | 2,338 / 2,338 | 0.919 | 0.841 | 0.078 |
| Dec 2 | 2,338 / 2,338 | 0.955 | 0.784 | 0.171 |
| Dec 3 | 2,338 / 2,338 | 1.022 | 0.857 | 0.164 |
| Dec 4 | 2,339 / 2,339 | 1.449 | 1.248 | 0.201 |

Savings use the simulator's reported differences before rounding the individual costs.

On November 24 and 30, the 95th-percentile completion time was 50 ms for retries and 10 seconds for splitting.

The November 30 cost interval for splitting versus single-attempt buy-now included zero (−0.119 to +0.038 bps).

</details>

### Completion speed and modeled delay

For 1,000-share orders on November 27 and 30, the 95th-percentile completion time at full depth was **5.025 seconds for retries** and **10 seconds for fixed splitting**.

At half depth, both reached 10 seconds.

The November 25 replay isolated the effects of modeled delay and usable depth by testing all four combinations.

| Modeled delay | Usable depth | Completion advantage of retries |
| --- | ---: | ---: |
| 50 ms | 100% | +1.2 pp |
| 250 ms | 100% | +1.0 pp |
| 50 ms | 50% | +14.7 pp |
| 250 ms | 50% | +14.7 pp |

Within this session and these settings, the depth assumption had the larger effect on completion.

## Historical controls

### Equal-retry check

The June 21, 2012 GOOG replay used the level-10 LOBSTER sample.

The experiment compared policies under matched execution opportunities to isolate the contribution of initial order sizing.

| Execution policy | Completed orders | Total orders |
| --- | ---: | ---: |
| Single immediate attempt | 754 | 2,338 |
| Immediate buying with retries | 1,887 | 2,338 |
| Depth-first execution | 1,886 | 2,338 |
| Fixed splitting | 1,486 | 2,338 |

Immediate buying with retries and depth-first execution differed by only one completed order when both had the same two retry opportunities.

The additional attempts explained nearly all of the earlier completion improvement in this replay.

At full depth, retries completed **17.2 percentage points** more orders than fixed splitting. The estimated all-order cost ranking reversed at a penalty of roughly 31 bps per unfilled share.

For 100 shares, both policies completed all 2,338 orders and splitting cost 0.126 bps less.

### Earlier cross-stock experiments

The June 21, 2012 LOBSTER replay also compared buying once with fixed splitting for 1,000 shares.

| Instrument | Buy-now completions | Fixed-split completions |
| --- | ---: | ---: |
| Amazon (AMZN) | 1,834 | 2,153 |
| Apple (AAPL) | 1,410 | 2,137 |
| Intel (INTC) | 2,338 | 2,338 |

For Intel, both strategies completed every order, while splitting increased the 95th-percentile execution cost from 1.874 to 4.289 bps.

The repository includes JSON reports for these experiments, the depth-first comparison and the equal-retry control.

## Metrics and inference

### Completion and fill metrics

- **Completion rate:** Fraction of orders filled entirely by the deadline.
- **Filled %:** Fraction of requested shares purchased, including partial fills.
- **Unfilled:** Average number of shares remaining per order.
- **P95 completion time:** The 95th percentile of execution time among completed orders.

### Execution cost

Execution cost measures the quantity-weighted fill price relative to the bid–ask midpoint at arrival.

$$
C_{\text{execution}} =
10{,}000 \left(\frac{P_{\text{VWAP}}}{M_0}-1\right)
$$

Where:

- $P_{\text{VWAP}}$ is the volume-weighted average execution price, including applicable modeled fees.
- $M_0$ is the bid–ask midpoint at order arrival.
- Execution cost is expressed in basis points.

Mean and P95 execution costs summarize completed orders.

### All-order cost

The all-order cost metric includes partially filled and entirely unfilled orders.

$$
C_{\text{all}}(p) =
C_{\text{marked}} +
p\left(\frac{Q_{\text{unfilled}}}{Q_{\text{requested}}}\right)
$$

Where:

- $C_{\text{marked}}$ is the order cost after valuing remaining shares at the deadline's best displayed ask, including applicable modeled fees.
- $p$ is the assumed penalty in basis points per unfilled share.
- $Q_{\text{unfilled}}$ is the remaining quantity.
- $Q_{\text{requested}}$ is the original order quantity.

The reported sensitivity uses penalties of **0, 5, 20 and 35 bps**.

### Paired comparisons

The completion advantage of retries at usable depth $d$ is defined as:

$$
G(d) =
100\left(
P_{\text{retries}}(d) -
P_{\text{split}}(d)
\right)
$$

Here, each probability is estimated using the fraction of matched orders completed by the deadline.

The effect of reducing usable depth is:

$$
\Delta G = G(50\%) - G(100\%)
$$

A positive value indicates that the completion advantage of retries increased when available depth was reduced.

### Statistical inference

The simulator uses an intraday block bootstrap to estimate uncertainty while preserving short-term dependence between nearby order windows.

- **Paired Δ:** The standard execution report compares cost with single-attempt buy-now on windows where both policies completed.
- **Paired depth intervals:** `compare_depth.py` estimates how much the retries-versus-split completion gap changes when usable depth is halved.
- **Confidence intervals:** Five-minute blocks are resampled within each session to estimate 95% confidence intervals.

Direct paired intervals for the completion gap at each individual depth and for the all-order cost difference remain future work.

## Reproduce the results

### Data sources

| Source | Dataset | Purpose |
| --- | --- | --- |
| [LOBSTER](https://php.lobsterdata.com/info/DataSamples.php) | Level-10 order book | Historical baseline and cross-stock experiments |
| [Databento](https://databento.com/) | Nasdaq TotalView-ITCH MBP-10 | Recent GOOG replay and forward evaluation |

### Data requirements

For the 2012 baseline, download the level-10 GOOG sample for June 21, 2012 and keep the ZIP intact.

For the 2026 sessions, export one CSV per instrument and trading date using the following settings.

| Setting | Value |
| --- | --- |
| Dataset | Nasdaq TotalView-ITCH |
| Dataset identifier | `XNAS.ITCH` |
| Schema | `MBP-10` |
| Instrument | GOOG |
| Encoding | CSV |
| Compression | None |
| Price format | Decimal |
| Timestamp format | ISO 8601 UTC or integer nanoseconds |
| Include symbol | Yes |
| Regular session | 14:30–21:00 UTC |
| November 27 early close | 14:30–18:00 UTC |

Include `ts_recv`, `instrument_id` and all ten levels of bid and ask prices and sizes.

Receive timestamps determine when quotes become visible to the simulator.

Raw market data is obtained separately from the providers.

### Setup

Place the relevant data files beside `execution.py` or supply their paths directly.

Run the following commands from the project root.

```bash
python execution.py --demo
python -m unittest -v
```

### Historical baseline

```bash
python execution.py LOBSTER_SampleFile_GOOG_2012-06-21_10.zip --sizes 100 1000 --output results/google-baseline
```

### November 27 early-close pilot

**Full depth**

```bash
python execution.py xnas-itch-20261127.mbp-10.csv --sizes 100 1000 --deadline-ms 10000 --latency-ms 50 --depth-pct 100 --output results/google-2026-11-27-pilot
```

**Half depth**

```bash
python execution.py xnas-itch-20261127.mbp-10.csv --sizes 1000 --deadline-ms 10000 --latency-ms 50 --depth-pct 50 --output results/google-2026-11-27-depth-only
```

### Full-session replay

The following example reproduces the December 4 experiment.

**Full depth**

```bash
python execution.py xnas-itch-20261204.mbp-10.csv --sizes 100 1000 --deadline-ms 10000 --latency-ms 50 --depth-pct 100 --output results/dec04-full
```

**Half depth**

```bash
python execution.py xnas-itch-20261204.mbp-10.csv --sizes 1000 --deadline-ms 10000 --latency-ms 50 --depth-pct 50 --output results/dec04-half
```

**Paired depth comparison**

```bash
python compare_depth.py results/dec04-full/orders.csv results/dec04-half/orders.csv
```

For other dates, substitute the matching CSV and change the output paths in all three commands.

To reproduce the November 25 latency-only and combined stress scenarios, use `--latency-ms 250` at 100% and 50% depth respectively.

Use separate output directories to preserve earlier results.

### Regenerate the research visualization

The visualization uses Matplotlib and the saved aggregate session results.

```bash
python -m pip install matplotlib
python figures/plot_goog.py
```

### Additional configuration

```bash
python execution.py --help
```

## Project structure

| File or directory | Purpose |
| --- | --- |
| `execution.py` | Execution simulator and policy comparison |
| `market_depth.py` | Order-book data processing |
| `compare_depth.py` | Paired depth analysis and confidence intervals |
| `validate_fills.py` | Comparison against recorded executions |
| `test_execution.py` | Automated unit tests |
| `results/` | Session-level simulation summaries |
| `figures/` | Research visualizations and plotting code |
| `figures/goog_sessions.csv` | Aggregate data used for visualization |
| `figures/plot_goog.py` | Reproducible plotting script |
| `README.md` | Research methodology and findings |

### Simulation outputs

Each execution replay produces the following files.

| Output | Contents |
| --- | --- |
| `summary.json` | Settings, aggregate metrics and runtimes |
| `orders.csv` | Individual simulated order outcomes |

The paired comparison uses the two order files from the same session.

If the files have been renamed, supply their current paths to `compare_depth.py`.

## Runtime

One local November 27 full-depth replay produced the following measurements.

| Metric | Result |
| --- | ---: |
| Order-book quotes | 1,680,206 |
| Simulated policy trials | 12,580 |
| Data loading time | 43.443 seconds |
| Replay time | 0.293 seconds |

Loading and parsing accounted for most of the elapsed time in this run.

## Limitations

The simulator deducts shares previously consumed at the same price within an order. This prevents double counting but can understate replenishment when new shares arrive at that price.

The current model excludes several features of live execution.

- Hidden liquidity.
- Multi-venue order routing.
- Market response to simulated orders.
- Dynamic replenishment beyond the existing fill assumptions.

The nine recent sessions cover a single instrument. The historical cross-stock experiments share one trading date.

The confidence intervals quantify within-session uncertainty. Generalization across future trading dates, instruments and market regimes requires additional evaluation.

Measuring live fill accuracy requires matched execution records.

## Next research question

**Can we identify market conditions in advance that indicate when retries become preferable to fixed splitting?**

The observed variation in execution performance motivates an investigation into whether information available at order arrival can support a systematic execution decision.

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

1. Develop the decision rule using the nine existing GOOG sessions.
2. Freeze model features, thresholds and evaluation criteria.
3. Evaluate on unseen GOOG trading dates.
4. Test cross-instrument generalization using MSFT.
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
- [ ] Evaluate cross-instrument performance using MSFT.
- [ ] Develop a completion-constrained execution decision rule.
- [ ] Evaluate predictive performance on unseen sessions.
- [ ] Validate simulated fills against matched execution records.

## References

- [Databento — Historical Market Data](https://databento.com/)
- [LOBSTER — Limit Order Book Data Samples](https://php.lobsterdata.com/info/DataSamples.php)