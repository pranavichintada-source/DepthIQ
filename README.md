
# Deadline-Constrained Trade Execution

A Python simulator for a practical execution question: **when does buying immediately and retrying unfinished shares improve the odds of finishing enough to justify the extra cost?**

The simulator replays historical Nasdaq order-book updates. It compares execution policies on identical order windows and measures full completion, time to completion, and estimated cost, including the cost assigned to unfilled shares.

## Key findings

- **Available liquidity changed the outcome.** Across three GOOG sessions in November 2026, immediate buying with retries completed **0.3–1.2 percentage points** more 1,000-share orders than fixed splitting at full displayed depth. When the replay allowed only half of displayed depth, the advantage widened to **10.3–14.7 percentage points**.
- **More completions came with a cost trade-off.** At full depth, fixed splitting had lower estimated all-order costs on all three recent dates at every tested penalty. At half depth, the cost ranking depended on the session and the penalty assigned to unfilled shares.
- **The baseline mattered.** In the 2012 GOOG replay, immediate buying with retries completed **1,887** orders and depth-first execution completed **1,886** when both had the same retry opportunities. A single immediate attempt completed **754**. Giving both policies the same retry schedule isolated the initial sizing decision and showed how little it added in that replay.

## Quick start

Requires Python 3.10 or newer. The demo and tests use the standard library and run without market data.

```bash
python execution.py --demo
python -m unittest -v
```

## Experimental design

Each policy faces the same order size, starting time, and deadline within a session. The main experiment uses **1,000-share buy orders**, a **10-second deadline**, and a **50 ms modeled execution delay**. Recent sessions are replayed at both 100% and 50% of displayed depth. The 50% setting is a stress scenario that limits how many displayed shares the simulator can use.

The primary comparison is between two policies with the same scheduled execution opportunities:

- **Immediate buy with retries (`buy_now_retries`).** Request the full remaining quantity at each attempt.
- **Fixed split (`split`).** Request roughly one-third of the original order on each of the first two attempts, then request the remainder at the deadline.

The simulator also includes a single immediate attempt, a spread-triggered attempt, and a depth-first policy that caps its first request using visible liquidity.

## GOOG replay results

| Trading session | Usable displayed depth | Completed with retries | Completed with fixed split | Completion gap |
| --- | ---: | ---: | ---: | ---: |
| June 21, 2012 | 100% | 1,887 / 2,338 | 1,486 / 2,338 | +17.2 pp |
| November 24, 2026 | 100% | 2,337 / 2,338 | 2,329 / 2,338 | +0.3 pp |
| November 24, 2026 | 50% | 2,192 / 2,338 | 1,851 / 2,338 | +14.6 pp |
| November 25, 2026 | 100% | 2,333 / 2,339 | 2,306 / 2,339 | +1.2 pp |
| November 25, 2026 | 50% | 2,044 / 2,339 | 1,701 / 2,339 | +14.7 pp |
| November 27, 2026 (early close) | 100% | 1,258 / 1,258 | 1,252 / 1,258 | +0.5 pp |
| November 27, 2026 (early close) | 50% | 1,148 / 1,258 | 1,019 / 1,258 | +10.3 pp |
| November 30, 2026 (forward test) | 100% | 2,338 / 2,338 | 2,333 / 2,338 | +0.21 pp |
| November 30, 2026 (forward test) | 50% | 2,244 / 2,338 | 1,991 / 2,338 | +10.82 pp |

`pp` means percentage points. One basis point (`bp`) equals 0.01%.

**Cost sensitivity.** At a 35-bp penalty per unfilled share and half depth, fixed splitting scored cheaper by **0.132 bps** on November 24 and **0.307 bps** on November 27. Retries scored cheaper by **0.081 bps** on November 25. These are differences in the estimated average cost across all orders.

**Order size.** Both strategies completed every 100-share order at full depth in the 2012, November 25, and November 27 replays. Fixed splitting scored cheaper by **0.126**, **0.132**, and **0.238 bps**, respectively.

**Execution time.** On November 27 at full depth, the 95th-percentile completion time among finished 1,000-share orders was **5.025 seconds** for retries and **10 seconds** for fixed splitting. At half depth, both reached **10 seconds**. On November 25, increasing modeled delay from 50 to 250 ms moved the full-depth completion gap from **1.2 to 1.0 pp**. At half depth, the gap rounded to **14.7 pp** at both delays.

### Paired effect of reducing usable depth

For 1,000-share GOOG orders, I matched the same order windows across both
strategies and both depth settings. I measured how much the completion-rate
gap between retries and fixed splitting widened at half depth and estimated
95% confidence intervals by resampling five-minute blocks within each session.

| Session | Matched windows | Increase in retries’ completion advantage | 95% interval |
| --- | ---: | ---: | ---: |
| November 24, 2026 | 2,338 | +14.24 pp | +12.44 to +16.16 pp |
| November 25, 2026 | 2,339 | +13.51 pp | +11.34 to +15.64 pp |
| November 27, 2026 (early close) | 1,258 | +9.78 pp | +7.23 to +12.62 pp |
| November 30, 2026 (forward test) | 2,338 | +10.61 pp | +9.07 to +12.11 pp |

 On the first forward-test day, the pilot pattern repeated. At half depth, immediate buying with
 retries completed 253 more orders than fixed splitting. Fixed splitting had lower estimated all-order 
 cost at all four tested penalties at both depths. At half depth and a 35-bp penalty per unfilled share,
 splitting was still 0.113 bps cheaper.

The completion gap widened in all three sessions under the simulator’s
half-depth assumption. These intervals describe uncertainty within each
session. Generalization to other dates and stocks remains to be tested.

## Metrics and inference

- **Completion rate** is the share of orders filled in full by the deadline. **Filled %** counts shares bought across all orders, including partial fills.
- **Execution cost** measures the quantity-weighted fill price relative to the bid–ask midpoint at order arrival.
- **All-order cost** marks remaining shares at the deadline’s best displayed ask and adds a penalty per unfilled share. The penalty changes the score while leaving simulated fills fixed. The reported sensitivity uses **0, 5, 20, and 35 bps**.
- **Confidence intervals** currently use an intraday block bootstrap for comparisons against single-attempt buy-now. The retries-versus-split results above are point estimates. Direct paired intervals for that comparison and for the change in the completion gap under reduced depth are still pending.

## Reproduce the results

Use the level-10 GOOG archive from [LOBSTER](https://php.lobsterdata.com/info/DataSamples.php) for the 2012 replay. Keep the archive zipped. For recent runs, export **GOOG · Nasdaq TotalView-ITCH (`XNAS.ITCH`) · MBP-10 · CSV** from [Databento](https://databento.com/), using decimal prices and receive timestamps. The November 24 and 25 requests covered **14:30–21:00 UTC**. The November 27 early-close request covered **14:30–18:00 UTC**.

Place the files beside `execution.py` or pass their paths directly.

```bash
python execution.py LOBSTER_SampleFile_GOOG_2012-06-21_10.zip --sizes 100 1000 --output results/google-baseline
python execution.py xnas-itch-20261127.mbp-10.csv --sizes 100 1000 --deadline-ms 10000 --latency-ms 50 --depth-pct 100 --output results/google-2026-11-27-pilot
python execution.py xnas-itch-20261127.mbp-10.csv --sizes 1000 --deadline-ms 10000 --latency-ms 50 --depth-pct 50 --output results/google-2026-11-27-depth-only
```

For November 24 or 25, use the corresponding CSV and a separate output directory for each run. Add `--latency-ms 250` for the longer-delay scenarios. Run `python execution.py --help` for the available settings.

Each run writes `summary.json` with settings, aggregate metrics, and timings, plus `orders.csv` with individual simulated outcomes. Raw market-data inputs are obtained separately from their providers.

## Runtime

One local November 27 full-depth run loaded **1.68 million quotes in 43.4 seconds** and replayed **12,580 simulated policy trials in 0.29 seconds**. Loading and parsing dominated runtime in that run.

## Results

### Equal-retry check

In the 2012 GOOG replay, buying immediately with retries completed **1,887** of 2,338 simulated 1,000-share orders. Depth-first execution completed **1,886** with the same retry opportunities. A single immediate attempt completed **754**. The extra attempts explained nearly all of the original completion gain in this replay.

### Completion and market depth

These runs compare immediate buying with retries against fixed splitting for 1,000-share orders with a 10-second deadline and a 50 ms modeled delay. Each policy faced the same order windows within a session.

| GOOG session | Usable displayed depth | Completed with retries | Completed with fixed split | Retries’ advantage |
| --- | ---: | ---: | ---: | ---: |
| June 21, 2012 | 100% | 1,887 / 2,338 | 1,486 / 2,338 | +17.2 pp |
| November 24, 2026 | 100% | 2,337 / 2,338 | 2,329 / 2,338 | +0.3 pp |
| November 24, 2026 | 50% | 2,192 / 2,338 | 1,851 / 2,338 | +14.6 pp |
| November 25, 2026 | 100% | 2,333 / 2,339 | 2,306 / 2,339 | +1.2 pp |
| November 25, 2026 | 50% | 2,044 / 2,339 | 1,701 / 2,339 | +14.7 pp |
| November 27, 2026 (early-close pilot) | 100% | 1,258 / 1,258 | 1,252 / 1,258 | +0.5 pp |
| November 27, 2026 (early-close pilot) | 50% | 1,148 / 1,258 | 1,019 / 1,258 | +10.3 pp |
| November 30, 2026 (forward test) | 100% | 2,338 / 2,338 | 2,333 / 2,338 | +0.21 pp |
| November 30, 2026 (forward test) | 50% | 2,244 / 2,338 | 1,991 / 2,338 | +10.82 pp |

`pp` means percentage points. Half depth is a stress assumption that limits the simulator to half of the displayed shares.

### Paired effect of reducing usable depth

For each session, I matched the same order windows across both strategies and both depth settings. I estimated 95% confidence intervals by resampling five-minute blocks within each session.

| GOOG session | Matched windows | Increase in retries’ completion advantage | 95% confidence interval |
| --- | ---: | ---: | ---: |
| November 24, 2026 | 2,338 | +14.24 pp | +12.44 to +16.16 pp |
| November 25, 2026 | 2,339 | +13.51 pp | +11.34 to +15.64 pp |
| November 27, 2026 (early-close pilot) | 1,258 | +9.78 pp | +7.23 to +12.62 pp |
| November 30, 2026 (forward test) | 2,338 | +10.61 pp | +9.07 to +12.11 pp |

The completion gap widened under half depth on all three pilot dates and again on the first forward-test day. All four intervals were above zero. These intervals describe uncertainty within each session. They do not quantify how the effect varies across future sessions or other stocks.

### Estimated cost and order size

At full depth, fixed splitting had lower estimated all-order cost for 1,000-share orders on all four 2026 dates at every tested penalty. At half depth and a **35-bp penalty per unfilled share**, splitting scored **0.132 bps cheaper** on November 24 and **0.307 bps cheaper** on November 27. Retries scored **0.081 bps cheaper** on November 25. In the 2012 full-depth replay, the estimated cost ranking flipped at roughly **31 bps** per unfilled share.

On November 30 at half depth, retries completed **253 more orders**, and fixed splitting scored cheaper at all four tested penalties. Splitting’s estimated cost advantage was **0.113 bps** at the highest tested penalty of 35 bps per unfilled share.

Both strategies completed every 100-share order at full depth in the 2012, November 25, and November 27 replays. Fixed splitting scored **0.126**, **0.132**, and **0.238 bps** cheaper, respectively. One basis point equals 0.01%. Changing the unfilled-share penalty changes the cost score while leaving the simulated fills fixed.

### Completion speed and modeled delay

On November 27 at full depth, the 95th-percentile completion time among finished 1,000-share orders was **5.025 seconds** for retries and **10 seconds** for fixed splitting. At half depth, both reached **10 seconds**. November 30 showed the same completion times at both depth settings.

On November 25, increasing the modeled delay from 50 to 250 ms changed the completion advantage from **1.2 to 1.0 percentage points** at full depth. At half depth, the advantage rounded to **14.7 percentage points** at both delays. Within this session and these settings, reducing usable depth had the larger effect on the completion gap.

## Limitations and next evaluation

At each simulated fill time, the replay walks displayed sell prices from cheapest upward. It deducts shares previously consumed at the same price within an order. This avoids double-counting displayed liquidity and can undercount replenishment when new shares arrive at that price. Hidden liquidity, routing, and the market’s response to the simulated order are outside the model. Measuring live fill accuracy requires matched execution records.

The current evidence covers one ticker, three recent pilot sessions, and the first day of the November 30–December 4 forward test. The paired confidence intervals for the change in the completion gap are complete for these four sessions.

1. **Finish the forward test.** Keep the primary comparison fixed at 1,000 shares, a 10-second deadline, a 50 ms modeled delay, and 100% versus 50% usable depth. Continue scoring the same four penalties and report each session separately.
2. **Estimate uncertainty for completion and cost.** Add direct paired intervals for the retries-versus-split completion gap at each depth and for the all-order cost difference.
3. **Audit liquidity replenishment.** Test whether the policy rankings change under different assumptions about new shares arriving at a previously consumed price.
4. **Evaluate a completion-constrained decision rule.** Specify a completion target and compare the estimated all-order cost of policies that meet it. Fix the rule on development data and evaluate it on later sessions and additional tickers.