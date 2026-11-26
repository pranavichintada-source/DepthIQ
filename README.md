# Deadline-Constrained Trade Execution

You have a buy order and a deadline. Should you send the whole order now, split it into smaller purchases, or wait for a narrower gap between the best buy and sell quotes? This simulator replays those choices plus a schedule that uses available depth on the same historical quotes and measures cost, completion, and speed.

## Quick start

Requires Python 3.10+ with no dependencies.

```bash
python execution.py --demo
python -m unittest -v
```

For historical replay, download the **level 10** Amazon, Apple, and Intel sample ZIPs from [LOBSTER](https://php.lobsterdata.com/info/DataSamples.php). Keep the ZIPs intact. Use their actual filenames or rename them as shown.

```bash
python execution.py AMZN.zip AAPL.zip INTC.zip --output results
```

The default run tests 1, 100, and 1,000 shares with a 10-second deadline, a 50-ms delay, and a 5-cent spread cutoff. Change them with `--sizes`, `--deadline-ms`, `--latency-ms`, and `--cutoff-cents`. Use `--help` to see all options. With `--output`, the program writes `orders.csv` for individual trials and `summary.json` for the settings, metrics, and timings.

## Results for 1,000 shares

Each policy faced the same 2,338 windows per stock on June 21, 2012. The table compares splitting with buying immediately.

| Stock | Orders completed, now → split | Split cost difference on paired completions | P95 cost, now → split |
|---|---:|---:|---:|
| Amazon | 1,834 → 2,153 | −1.112 bps | 9.988 → 8.877 bps |
| Apple | 1,410 → 2,137 | −0.615 bps | 4.586 → 4.251 bps |
| Intel | 2,338 → 2,338 | −0.080 bps | 1.874 → 4.289 bps |

On Apple, splitting raised completion from 60.3% to 91.4%. On Intel, both policies completed every order and splitting increased the expensive end of the cost distribution. For all three stocks, the split policy's 95th-percentile completion time was 10 seconds. Immediate orders that completed took the assumed 50 ms.

## How to read the output

- **Complete and filled %.** Complete counts orders that bought every requested share by the deadline. Filled % counts the fraction of all requested shares bought, so it includes partial fills.
- **Mean and P95 cost.** Cost compares the quantity-weighted fill price to the midpoint of the best quoted buy and sell prices when the order arrived. One basis point (bp) equals 0.01% of that reference price. The mean and 95th percentile cover fully completed orders for each policy, so the groups can differ.
- **Paired Δ.** Average cost difference versus buy-now on windows where both policies completed. Negative means cheaper. The JSON includes the number of paired trials. Read this alongside completion because it excludes windows where either policy failed to finish.
- **P95 time.** Roughly 95% of completed orders finished within this simulated time. The load and replay timings separately measure how long the Python program took. JSON includes policy trials per second.

## Replay assumptions and verification

Buy-now attempts the full quantity at arrival plus the configured delay. Split attempts about one-third initially, one-third halfway through the available execution window, and whatever remains at the deadline. Depth-first initially requests up to the executable shares visible at arrival, then attempts to complete any remainder halfway through the execution window and at the deadline. Wait sends the full quantity at the first qualifying spread or times dispatch to execute at the deadline. Each fill walks the displayed sell prices from cheapest upward. Previous simulated fills at a price are subtracted from later displayed size at that price within the same order. This conservative assumption avoids double counting but can undercount replenishment.

The replay converts quote timestamps to milliseconds, rounds fractional milliseconds upward, and uses the last available snapshot at each modeled time. It skips windows with invalid book states or halt markers. The tests check weighted prices, partial fills, quote timing, deadline fallback, and repeated use of displayed depth.

The sample spans one historical date. Displayed quotes approximate available liquidity. Actual orders may affect other traders and may receive different fills. The replay excludes fees, hidden liquidity, routing, and market reaction to our orders. The 5-cent rule came from the earlier Amazon calibration, so treat Amazon as in-sample for that setting and Apple and Intel as same-day cross-stock checks. For time-based validation, freeze policy settings and test on later sessions, reporting results separately by date, size, and market conditions.

## Uncertainty and stress tests

The console and JSON report 95% bootstrap intervals for two paired comparisons against buy-now:

- **Cost difference**, in basis points, on windows where both policies completed.
- **Completion-rate difference**, in percentage points, across all eligible windows.

The simulator groups nearby trials into five-minute blocks, draws whole blocks with replacement 2,000 times, and recomputes each difference. Pairing keeps each policy matched to the same starting quote. Resampling whole blocks retains some intraday dependence. Intervals are approximate and may be asymmetric. Estimates with fewer than ten contributing blocks omit the interval. These are individual intervals, with no adjustment for testing multiple stocks or policies. They quantify variation within the sample assumptions and cannot capture between-day variation or systematic errors in fill simulation.

```bash
python execution.py AMZN.zip AAPL.zip INTC.zip --output results/base
python execution.py AMZN.zip AAPL.zip INTC.zip --block-minutes 15 --output results/longer-blocks
python execution.py AMZN.zip AAPL.zip INTC.zip --depth-pct 50 --latency-ms 250 --fee-per-share 0.003 --output results/stress
```

The combined stress case makes only half of displayed shares eligible at each price (rounded down), raises the modeled delay from 50 to 250 ms, and adds an illustrative flat charge of $0.003 per filled share. These settings are scenario assumptions. A common per-share fee raises each completed order's absolute cost and cancels in the paired cost difference. Use the three options individually to isolate their effects. Example JSON files record the exact settings and results.

### Validation on later dates and real fills

For out-of-time testing, freeze the settings, pass level-10 LOBSTER-format archives from later sessions as inputs, and compare per-session paired cost and completion deltas. Evaluate across quiet and fast markets before pooling results. With enough independent dates, resample full days for between-day uncertainty. The included one-day sample produces within-session intervals only.

To estimate actual fill error, match simulator orders to execution logs by symbol, arrival time, requested size, and dispatch schedule. Compare simulated and recorded completion by the same deadline, and compute signed bias and mean absolute error of average fill prices on matched completed orders. Include partial fills in the completion comparison. No matched execution logs are included, so live fill error is unmeasured.


## Depth-first policy evaluation

The new schedule checks visible sell-side depth at arrival. It tries to complete the order early where possible and gives unfilled shares up to two additional execution opportunities. This rule has no parameters fitted to Google or Microsoft. Those symbols were added after the initial three-stock experiment and use the same historical date.

| 1,000 shares | Buy now | Fixed split | Depth-first |
|---|---:|---:|---:|
| Google, base | 754 / 2,338 | 1,486 / 2,338 | 1,886 / 2,338 |
| Google, stress | 60 / 2,338 | 196 / 2,338 | 331 / 2,338 |
| Microsoft, base and stress | 2,338 / 2,338 | 2,338 / 2,338 | 2,338 / 2,338 |

On base-case Google, depth-first completed more orders than fixed splitting. Its P95 cost among completed orders was 12.146 bps versus 10.376 bps for fixed splitting. Those cost groups contain different windows, so the figures describe what each policy actually completed in the replay. On Microsoft, depth-first matched buy-now and completed orders after the configured 50 ms in the base case. Google under stress completed only 14.2% with depth-first. Treat completion as the first criterion for deadline-critical orders and evaluate cost and timing alongside it.

```bash
python execution.py GOOG.zip MSFT.zip --output results/cross-ticker
python execution.py GOOG.zip MSFT.zip --depth-pct 50 --latency-ms 250 --fee-per-share 0.003 --output results/cross-ticker-stress
```

The included cross-ticker JSON files contain the four-policy evaluation. The earlier example JSON files preserve the original three-policy experiment.

### Run the fill validation tool

```bash
python validate_fills.py results/cross-ticker/orders.csv recorded.csv
```

Normalize recorded fills to CSV columns `dataset,arrival_ms,size,policy,filled,cost_bps`. Use a unique dataset label per symbol and session, the same order schedule and fee convention, and count only shares filled by the simulated deadline. Match `dataset` to the exact label in the replay export. Express recorded cost against the same arrival midpoint. The tool reports unmatched rows, completion agreement, mean absolute share error, and cost bias and absolute error where both orders completed. Test fixtures verify the calculation. Estimating live error requires corresponding actual execution records. The five public LOBSTER ticker samples used here share one date. A separate-date Nasdaq depth feed, such as Databento Nasdaq TotalView MBP-10, requires conversion to the replay input or a dedicated reader before it can be used for out-of-time validation.

## Equal-retry control and deadline cost

The equal-retry control requests the whole remainder at the first attempt, halfway, and at the deadline. Depth-first uses those same times but caps its first request at the depth visible before the configured delay. That isolates the value of the cap. On 1,000-share Google orders, equal-retry completed 1,887 of 2,338 versus 1,886 for depth-first. Under stress it completed 334 versus 331. Both completed all Microsoft orders in both scenarios. Retry opportunities explain the earlier completion advantage on these samples.

Reports now include mean unfilled shares and an all-order cost estimate. Unfilled shares are marked at the deadline's displayed best ask plus an illustrative penalty, defaulting to five basis points per unfilled share. This is an accounting scenario for missed orders and does not imply the remainder could fill at that price. The raw CSV includes the mark with no penalty, so thresholds such as 0, 5, and 20 bps can be compared from the same replay. On Google, the equal-retry rule left an average of 38.2 shares unfilled versus 69.1 for fixed splitting. At a five-basis-point penalty its all-order score was nevertheless higher than fixed splitting, 5.914 versus 5.109 bps. Completion and cost need to be read together.

## November forward paper test

Use Nov 23–25 and the Nov 27 shortened session as an initial recent-data check. Nasdaq is closed Nov 26 and closes at 1 p.m. Eastern Nov 27. Reserve Nov 30–Dec 4, 2026 for the forward evaluation. Keep settings fixed across the week.

- Use GOOG and MSFT, sizes 100 and 1,000, a 10-second deadline, and 50 ms modeled delay. Compare the equal-retry control with fixed split. Keep depth-first and the other policies in the output for context.
- Use one full regular-session Databento Nasdaq TotalView MBP-10 CSV per symbol and date. Export decimal prices and ISO UTC timestamps or integer nanosecond timestamps. Include `ts_recv`, `instrument_id`, and the standard MBP-10 bid and ask columns. Restrict exports to the desired session hours. Name files with the symbol and date. The reader uses receive times as quote visibility times. Source fees, depth haircut and modeled send delay are scenario inputs.
- Compare results by session and by order size. Include completion, unfilled shares, P95 completion time, and all-order cost under 0, 5, and 20 bps penalty scenarios. Treat intervals in each report as within-session estimates. A five-day campaign is a small sample for drawing conclusions across days.
- Real fill accuracy requires recorded orders and is measured separately using `validate_fills.py`.

```bash
python execution.py GOOG_2026-11-30.csv MSFT_2026-11-30.csv --sizes 100 1000 --output results/2026-11-30
```

## Google baseline — June 21, 2012

I replayed 2,338 simulated 1,000-share buy orders per strategy with a
10-second deadline. Buying immediately with retries completed 80.7%
of orders, compared with 63.6% for fixed splitting.

Fixed splitting had the lower estimated cost at a 5-bps penalty per
unfilled share. Retries had the lower estimated cost at 35 bps.
The two strategies broke even at roughly 31 bps in this session.