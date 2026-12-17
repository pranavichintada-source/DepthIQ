# Execution results

[Back to README](../README.md)

## Matched order sizing experiment

The common grid retained 19,962 of 19,962 scheduled windows. Each of the nine dates receives equal weight. The fixed control uses the same timestamps as the six ratio tests. The original single-stock results below use different eligibility rules.

The completion gap is retries minus splitting. The table reports the half-depth gap minus the full-depth gap in percentage points. The last column counts only dates where GOOG widened and MSFT narrowed.

| Size | GOOG change | MSFT change | Absolute difference | Original pattern |
|---|---:|---:|---:|---:|
| 1,000 shares | +13.85 | −10.89 | 24.74 | 9/9 |
| 25% | +0.20 | +1.11 | 0.91 | 0/9 |
| 50% | +4.15 | +8.76 | 4.61 | 0/9 |
| 100% | +13.95 | +6.29 | 7.66 | 0/9 |
| 150% | −20.29 | −18.24 | 2.05 | 0/9 |
| 200% | −17.74 | −14.73 | 3.01 | 0/9 |
| 300% | −2.32 | −3.05 | 0.73 | 0/9 |

The mean changes had matching signs at every ratio. The final column does not establish daily agreement in both directions. With orders at 300% of arrival depth and half the shares usable, retries averaged just 0.39% completion for GOOG and 1.40% for MSFT. A small gap can reflect both policies rarely finishing.

### Cost and completion at 100% of arrival depth

With half the shares usable, retries raised average completion but the cost ranking depended on how the simulator valued remaining shares. Positive cost differences favor splitting. Negative differences favor retries.

| Stock | Retry completion | Split completion | Gap (pp) | Cost at 5 bp | Cost at 20 bp |
|---|---:|---:|---:|---:|---:|
| GOOG | 48.91% | 30.62% | +18.30 | +0.094 | −0.584 |
| MSFT | 50.84% | 35.05% | +15.79 | +0.123 | −0.581 |

Costs are in basis points. Gaps use unrounded rates. The sign change in the depth effect between 100% and 150% does not locate an exact threshold. These exploratory estimates do not establish causality or out-of-sample performance.

[All 28 scenarios](../results/normalized/report.md) · [Daily metrics](../results/normalized/metrics.csv) · [Within-session intervals](../results/normalized/depth_effects.csv)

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

## MSFT replay results

The MSFT replication used the same nine dates and execution settings as GOOG. It covered **19,963 windows** per policy at each depth for 1,000-share orders. The MSFT comparison followed the GOOG analysis.

| MSFT session | Windows | Full gap | Half gap | Change | 95% interval for change |
| --- | ---: | ---: | ---: | ---: | ---: |
| Nov 23 | 2,338 | +7.70 | +0.60 | -7.10 | -8.69 to -5.48 |
| Nov 24 | 2,339 | +11.20 | +1.24 | -9.96 | -12.15 to -7.86 |
| Nov 25 | 2,338 | +13.52 | +1.71 | -11.80 | -13.59 to -10.09 |
| Nov 27 | 1,258 | +10.10 | +1.59 | -8.51 | -11.12 to -6.04 |
| Nov 30 | 2,338 | +19.33 | +1.15 | -18.18 | -20.44 to -15.92 |
| Dec 1 | 2,338 | +14.76 | +1.97 | -12.79 | -15.01 to -10.50 |
| Dec 2 | 2,338 | +8.90 | +0.94 | -7.96 | -9.93 to -6.16 |
| Dec 3 | 2,338 | +10.27 | +2.22 | -8.04 | -9.75 to -6.41 |
| Dec 4 | 2,338 | +15.48 | +1.80 | -13.69 | -15.60 to -11.69 |

All nine within-session intervals lie below zero. The negative change means the lead shrank. Retries still completed more orders at both depths on each day. The intervals estimate each stock’s response separately and do not directly test the difference between stocks.

### Completion and residual shares

| Depth | Policy | Completed | Completion rate | Mean shares remaining | Daily P95 time |
| --- | --- | ---: | ---: | ---: | ---: |
| 100% | Retries | 5,664 | 28.37% | 228.14 | 10 s |
| 100% | Split | 3,172 | 15.89% | 261.09 | 10 s |
| 50% | Retries | 678 | 3.40% | 567.92 | 10 s |
| 50% | Split | 386 | 1.93% | 576.43 | 10 s |

Counts pool all nine sessions. Mean shares remaining weight each daily mean by its window count. The daily P95 among completed orders reached the deadline in all nine sessions for both policies at both depths.

### Cost sensitivity

At a 5 bp penalty, splitting cost less on eight dates at full depth and four dates at half depth. At both depths, splitting cost less on all nine dates at zero penalty, and retries cost less on all nine at 20 and 35 bps. Some differences were as small as 0.001 bps.

<details>
<summary>Daily MSFT all-order cost differences in bps, retries minus split</summary>

Positive values favor splitting. Negative values favor retries.

| Date | Depth | 0 bp | 5 bp | 20 bp | 35 bp |
| --- | ---: | ---: | ---: | ---: | ---: |
| Nov 23 | 100% | +0.166 | +0.038 | -0.347 | -0.731 |
| Nov 23 | 50% | +0.034 | +0.013 | -0.051 | -0.114 |
| Nov 24 | 100% | +0.163 | +0.008 | -0.458 | -0.923 |
| Nov 24 | 50% | +0.021 | -0.010 | -0.105 | -0.200 |
| Nov 25 | 100% | +0.255 | +0.087 | -0.417 | -0.920 |
| Nov 25 | 50% | +0.050 | +0.007 | -0.123 | -0.253 |
| Nov 27 | 100% | +0.188 | +0.041 | -0.400 | -0.842 |
| Nov 27 | 50% | +0.051 | +0.006 | -0.128 | -0.263 |
| Nov 30 | 100% | +0.282 | +0.074 | -0.549 | -1.173 |
| Nov 30 | 50% | +0.043 | -0.009 | -0.163 | -0.318 |
| Dec 1 | 100% | +0.247 | +0.058 | -0.508 | -1.075 |
| Dec 1 | 50% | +0.055 | -0.001 | -0.169 | -0.337 |
| Dec 2 | 100% | +0.134 | -0.002 | -0.410 | -0.817 |
| Dec 2 | 50% | +0.022 | -0.009 | -0.104 | -0.198 |
| Dec 3 | 100% | +0.186 | +0.033 | -0.426 | -0.885 |
| Dec 3 | 50% | +0.049 | +0.001 | -0.145 | -0.291 |
| Dec 4 | 100% | +0.217 | +0.025 | -0.548 | -1.121 |
| Dec 4 | 50% | +0.047 | -0.009 | -0.176 | -0.343 |

</details>

## Liquidity across stocks

The audit sampled both stocks on a common 10-second grid at arrival and 50 ms later. It retained **19,653 of 19,962 windows (98.45%)** with valid snapshots less than one second old for both stocks at both times. The grid excludes the opening instant and requires the deadline to precede the close. The replay uses each file’s actual timestamps and its own validity checks, so its window counts differ.

| At the first attempt (+50 ms) | GOOG | MSFT |
| --- | ---: | ---: |
| Daily median ask depth, shares | 1,096–1,675 | 302–467.5 |
| Full depth covers 1,000 shares | 16,932 / 19,653 (86.15%) | 772 / 19,653 (3.93%) |
| Half depth covers 1,000 shares | 2,624 / 19,653 (13.35%) | 231 / 19,653 (1.18%) |

Each matched window has equal weight. These counts measure capacity at a single instant. During the remaining 9.95 seconds, the simulator can attempt additional purchases. For example, at full depth MSFT retries completed 28.37% of orders across the replay, even though few snapshots could cover the entire order immediately.

One possible explanation for the smaller MSFT gap at half depth is that both policies rarely finished. The matched experiment above scales order size to the depth visible at arrival. The two-stock comparison alone cannot establish causality.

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
