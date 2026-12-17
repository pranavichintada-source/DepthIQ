# Deadline-Constrained Trade Execution

**When is finishing a buy order worth paying more?**

This Python simulator replays historical Nasdaq order books to compare buying immediately with retries against splitting an order into fixed batches. It measures how often each strategy finishes by a deadline, how long it takes and what it costs when some shares remain unfilled.

## Does relative order size change the result?

Across **19,962 matched windows on nine dates**, halving usable depth widened the completion lead of retries for GOOG and narrowed it for MSFT on every date with a fixed 1,000-share order. At each of six sizes relative to displayed depth, that specific pattern occurred on **zero of nine dates**.

![Change in the completion lead of retries for a fixed order and six relative sizes](figures/normalized.png)

The bars show how the lead changed when usable depth fell from 100% to 50%. At 150% of arrival depth, the lead shrank for both stocks. Retries still completed more orders on average in all 28 stock, size and depth combinations.

**Cost depended on the penalty.** For orders equal to arrival depth with half the shares usable, splitting cost less on average for both stocks at a 5 bp penalty. Retries cost less at 20 bps.

[Matched replay results](docs/results.md#matched-order-sizing-experiment) · [Full scenario report](results/normalized/report.md)

## Fixed-size benchmarks

For 1,000-share orders, **retries completed more orders on all nine dates for both stocks** at both depth settings. Halving usable depth widened that advantage on every GOOG date and narrowed it on every MSFT date.

| Retries’ completion advantage | Full depth | Half depth |
| --- | ---: | ---: |
| GOOG, daily range | 0.04–1.92 pp | 10.25–22.74 pp |
| MSFT, daily range | 7.70–19.33 pp | 0.60–2.22 pp |

The gap is the percentage of orders completed with retries minus the percentage completed with fixed splitting. One percentage point (pp) means one additional completion per 100 orders.

- **Cost depends on the penalty for unfinished shares.** At full depth, splitting cost less on every GOOG date at all four penalties. For MSFT, splitting cost less every day at zero penalty, while retries cost less every day at 20 and 35 basis points (bps).
- **Order size matters.** At full depth, both policies completed all 19,964 GOOG orders for 100 shares. On MSFT, retries completed all 19,963 and splitting missed two.
- **Displayed liquidity differed sharply.** At the first attempt, the ten ask levels could cover 1,000 shares in **86.15% of GOOG snapshots** and **3.93% of MSFT snapshots** across matched times.
- **Experimental control.** In the 2012 GOOG replay, immediate buying with retries and depth-first execution finished one order apart when both had three opportunities to buy.

## Documentation

- [Results](docs/results.md) — daily completion counts, cost comparisons and confidence intervals
- [Methodology](docs/methodology.md) — execution rules, equations and statistical assumptions
- [Reproduction guide](docs/reproducibility.md) — data formats, commands and outputs
- [Research roadmap](docs/research-roadmap.md) — order sizing and evaluation on unseen data

## Quick start

Requires **Python 3.10 or newer**. The demo and tests use the standard library and run without market data.

```bash
python execution.py --demo
python -m unittest -v
```

## Research visualizations

![GOOG execution analysis](figures/goog-execution.png)

*Figure 1. Completion sensitivity and estimated execution costs across nine GOOG trading sessions. The left panel shows the change in completion advantage with 95% confidence intervals. The right panel shows cost differences under four unfilled-share penalties.*

![Median ask depth and the percentage of snapshots covering 1,000 shares for GOOG and MSFT](figures/liquidity.png)

*Figure 2. At 50 ms after arrival, daily median displayed depth exceeded 1,000 shares on every GOOG date and stayed below 500 on every MSFT date.*

## How the replay works

Each policy has 10 seconds to buy the requested quantity. The two main policies have the same three opportunities to buy at 0.050, 5.025 and 10.000 seconds after arrival.

- **Immediate retries** request the full remaining quantity each time.
- **Fixed splitting** requests roughly a third of the original order at each of the first two attempts, then requests the remainder.

The simulator buys from the lowest displayed ask upward across ten Nasdaq price levels. The half-depth stress test allows only half of the displayed shares at each level, rounded down. The all-order cost score values remaining shares at the deadline ask and adds a penalty to the unfilled portion.

## Scope and limitations

The 2026 sample covers GOOG and MSFT on November 23–25, 27 and 30 and December 1–4. November 27 was an early close. The liquidity audit matches 19,653 observation windows across stocks. The original fixed-size replays use each stock’s own valid windows. The sizing experiment uses a common grid without the audit’s one-second freshness filter.

The simulator cannot observe hidden liquidity or the market’s response to an order. It may undercount replenishment at previously consumed prices. Confidence intervals describe uncertainty within each session. Live fill accuracy remains unmeasured.

The six ratios were chosen after inspecting both stocks. The results are exploratory. Testing an adaptive policy on unseen dates remains future work.
