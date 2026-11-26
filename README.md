# Deadline-Constrained Trade Execution

A Python simulator that replays historical Nasdaq order-book data to compare how different strategies balance order completion, execution speed, and estimated cost. The main comparison is **buying immediately with retries** versus **splitting an order into fixed batches**.

**Main finding.** For 1,000-share GOOG orders on November 24 and 25, 2026, using half of the displayed market depth increased the completion advantage of retries from **0.3–1.2 to 14.6–14.7 percentage points**. The cheaper strategy depended on the trading day and the penalty assigned to unfilled shares.

## Quick start

Requires Python 3.10 or newer. The demo and tests run without downloading market data or installing extra packages.

```bash
python execution.py --demo
python -m unittest -v
```

## Google replay results

Each strategy faced the same order windows within each session. These runs used **1,000 shares**, a **10-second deadline**, and a **50 ms modeled delay**.

| Trading session | Available depth | Completed with retries | Completed with fixed split | Retries' advantage |
| --- | ---: | ---: | ---: | ---: |
| June 21, 2012 | 100% | 1,887 / 2,338 | 1,486 / 2,338 | +17.2 pp |
| November 24, 2026 | 100% | 2,337 / 2,338 | 2,329 / 2,338 | +0.3 pp |
| November 24, 2026 | 50% | 2,192 / 2,338 | 1,851 / 2,338 | +14.6 pp |
| November 25, 2026 | 100% | 2,333 / 2,339 | 2,306 / 2,339 | +1.2 pp |
| November 25, 2026 | 50% | 2,044 / 2,339 | 1,701 / 2,339 | +14.7 pp |

`pp` means percentage points. One basis point (`bp`) equals 0.01%.

- **Cost.** At full depth, fixed splitting scored cheaper on both 2026 dates at every tested penalty from 0 to 35 bps per unfilled share. At half depth and a 35-bps penalty, splitting scored 0.132 bps cheaper on November 24, while retries scored 0.081 bps cheaper on November 25.
- **Order size.** Both strategies completed every 100-share order on June 21, 2012 and November 25, 2026. Fixed splitting scored 0.126 and 0.132 bps cheaper, respectively.
- **Latency.** On November 25, increasing the modeled delay from 50 to 250 ms changed the completion advantage from 1.2 to 1.0 pp at full depth. At half depth, the advantage was 14.7 pp at both delays after rounding.
- **Equal-retry check.** On the 2012 Google session, immediate buying and depth-first completed 1,887 and 1,886 orders when both had the same two retries. The extra execution opportunities explained almost all of the completion improvement over buying once in that replay.

## How it works

The simulator runs five strategies on the same historical order windows. It can buy the full order immediately, buy immediately and retry, split the order into fixed batches, wait for a narrower bid–ask spread, or size the first attempt using displayed depth. At each simulated execution time, it buys from the cheapest available sell price upward.

**Completion** counts full orders filled by the deadline. **Filled %** also counts shares bought in partial orders. **Execution cost** is measured against the midpoint of the best buy and sell quotes when the order arrived. **All-order cost** values leftover shares at the deadline's best displayed sell price and adds a configurable penalty. Changing that penalty changes the score while leaving the simulated fills fixed.

## Reproduce the results

Use the level-10 GOOG ZIP from [LOBSTER](https://php.lobsterdata.com/info/DataSamples.php) for the 2012 replay. For the 2026 runs, use a [Databento](https://databento.com/) Nasdaq TotalView-ITCH MBP-10 CSV with decimal prices and receive timestamps. The November 24 and 25 requests covered the regular session from 14:30 to 21:00 UTC.

Keep the LOBSTER archive zipped. Put the data files beside `execution.py` or pass their full paths.

```bash
python execution.py LOBSTER_SampleFile_GOOG_2012-06-21_10.zip --sizes 100 1000 --output results/google-baseline
python execution.py xnas-itch-20261125.mbp-10.csv --sizes 100 1000 --output results/google-2026-11-25
python execution.py xnas-itch-20261125.mbp-10.csv --sizes 1000 --depth-pct 50 --output results/google-2026-11-25-depth-only
```

To reproduce November 24, use `xnas-itch-20261124.mbp-10.csv` and a separate output directory. To test longer delays, add `--latency-ms 250`. Run `python execution.py --help` for the available settings.

Each run writes `summary.json` with settings and aggregate metrics and `orders.csv` with individual simulated orders.

## Limitations

Displayed shares approximate available liquidity. The simulator does not model hidden liquidity, routing, or the market response to an order. The 95% intervals resample blocks within a session, so they describe intraday uncertainty. The two recent Google sessions provide an initial check across dates. Measuring live fill accuracy would require matched execution records, which can be compared with `validate_fills.py`.