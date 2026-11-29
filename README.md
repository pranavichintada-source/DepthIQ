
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

## Limitations and next evaluation

At each simulated fill time, the replay walks displayed sell prices from cheapest upward. It deducts shares previously consumed at the same price within an order. That avoids reusing displayed liquidity and can also undercount replenishment when new shares arrive at that price. Hidden liquidity, routing, and market response to the simulated order are outside the model. Live fill accuracy remains unmeasured without matched execution records.

The current evidence covers one primary ticker and three recent sessions, including an early close. The next evaluation will:

1. **Estimate direct paired uncertainty.** Compare retries with fixed splitting on identical windows for completion and all-order cost. Resample matched time blocks to estimate how much reduced depth changes the completion gap.
2. **Audit liquidity replenishment.** Check whether policy rankings are sensitive to how the replay treats shares that appear at a previously consumed price.
3. **Run the frozen November 30–December 4 comparison.** Keep order sizes, deadline, delay, depth scenarios, and penalty settings fixed. Report each session separately.
4. **Evaluate a completion-constrained decision rule.** Measure which policy has the lowest estimated cost at a predefined completion target. Fix the rule on development data and evaluate it on later sessions and additional tickers.
````