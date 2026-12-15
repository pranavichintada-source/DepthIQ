Deadline-Constrained Trade Execution
When is finishing a buy order worth paying more? This Python simulator replays historical Nasdaq order books to compare buying immediately with retries against splitting an order into fixed batches. It measures how often each strategy finishes by a deadline, how long it takes and what it costs when some shares remain unfilled.
Key findings
- Completion. Across nine 2026 GOOG sessions, retries completed 0.04–1.92 percentage points more 1,000-share orders than splitting at full displayed depth. When the simulator allowed only half the displayed shares, the advantage rose to 10.25–22.74 percentage points.
- Cost. At full depth, fixed splitting had lower estimated all-order cost on every date at every tested penalty. At half depth on December 4, retries completed 532 more orders. Splitting cost less at a 5 bp penalty, while retries cost less at 20 bps.
- Order size. At full depth, both strategies completed all 19,964 simulated 100-share orders. Splitting had lower mean cost on all nine dates.
- Experimental control. In a separate 2012 GOOG replay, immediate buying with retries and depth-first execution finished just one order apart when given the same number of attempts.
Quick start
Requires Python 3.10 or newer. The demo and tests use the standard library and run without market data.
python execution.py --demo
python -m unittest -v
Experimental design
The main comparison uses 1,000-share buy orders, a 10-second deadline and a 50 ms modeled delay. Each strategy faces the same starting times, order sizes and deadlines. The simulator also replays 100-share orders at full depth to measure how order size affects the trade-off.
Policy	Execution rule
Immediate buy with retries (buy_now_retries)	Request all remaining shares at each of three scheduled attempts.
Fixed split (split)	Request roughly one-third of the original size on each of the first two attempts, then request the entire remainder at the deadline.
Buy now (buy_now)	Request the full order once after the modeled delay.
Wait for spread (wait_for_spread)	Attempt the full order when the spread first meets the threshold, allowing for delay, or at the deadline.
Depth-first (depth_first)	Cap the first request at the usable depth visible at arrival, then retry the remainder.
With the baseline settings, retries and fixed splitting can execute at 0.050, 5.025 and 10.000 seconds after arrival. Keeping the schedule identical isolates the effect of how much each policy requests.

At each attempt, the simulator uses the latest visible quote and buys from the lowest ask upward through up to ten price levels. Full depth allows all displayed shares. Half depth limits usable shares at each level to 50%, rounded down. This stress scenario changes the simulator’s assumptions about accessible liquidity.
GOOG replay results
Completion and market depth
The 2026 pilot covers November 23, 24, 25 and 27. November 27 was an early close. The five sessions from November 30 through December 4 form the designated forward evaluation period. These historical replays cover 8,273 pilot windows and 11,691 evaluation windows for each policy at each depth.

The completion gap is the percentage of orders completed with retries minus the percentage completed with fixed splitting. The change is the half-depth gap minus the full-depth gap. All gaps and intervals below are in percentage points (pp). Calculations use the original counts before rounding.
GOOG session	Windows	Full gap	Half gap	Change	95% interval for change
Nov 23	2,338	+0.51	+11.98	+11.46	+9.53 to +13.39
Nov 24	2,338	+0.34	+14.59	+14.24	+12.44 to +16.16
Nov 25	2,339	+1.15	+14.66	+13.51	+11.34 to +15.64
Nov 27	1,258	+0.48	+10.25	+9.78	+7.23 to +12.62
Nov 30	2,338	+0.21	+10.82	+10.61	+9.07 to +12.11
Dec 1	2,338	+0.21	+12.15	+11.93	+9.88 to +14.07
Dec 2	2,338	+0.04	+11.25	+11.21	+9.53 to +12.88
Dec 3	2,338	+0.81	+21.90	+21.09	+18.86 to +23.18
Dec 4	2,339	+1.92	+22.74	+20.82	+18.50 to +23.08
<details>
<summary>Completed 1,000-share orders by strategy and depth</summary>Date	Windows	Retries 100%	Split 100%	Retries 50%	Split 50%
Nov 23	2,338	2,337	2,325	2,206	1,926
Nov 24	2,338	2,337	2,329	2,192	1,851
Nov 25	2,339	2,333	2,306	2,044	1,701
Nov 27	1,258	1,258	1,252	1,148	1,019
Nov 30	2,338	2,338	2,333	2,244	1,991
Dec 1	2,338	2,338	2,333	2,148	1,864
Dec 2	2,338	2,338	2,337	2,256	1,993
Dec 3	2,338	2,336	2,317	1,891	1,379
Dec 4	2,339	2,334	2,289	1,256	724
</details>Paired effect of reducing usable depth
Halving usable depth widened the completion gap on all nine dates. During the five evaluation sessions, the increase ranged from 10.61 pp on November 30 to 21.09 pp on December 3. December 4 had the largest half-depth gap, at 22.74 pp.

The comparison matches each 1,000-share order window across both strategies and both depth settings. Resampling five-minute blocks within a session preserves nearby observations together. All nine 95% confidence intervals for the change lie above zero. Each describes uncertainty within its own session. Variation across future dates and stocks remains an open question.
All-order cost sensitivity
The score values shares left over at the deadline at the best displayed ask, plus a penalty per unfilled share. Changing the penalty leaves simulated fills fixed. One basis point (bp) equals 0.01% of the reference price.

At full depth, splitting had lower estimated cost for 1,000-share orders on all nine dates at all four penalties. At half depth, retries had lower cost on two dates at 20 bps and four dates at 35 bps. Splitting cost less on all nine dates at 0 and 5 bps.

The table reports mean all-order cost of retries minus mean all-order cost of splitting at half depth, in basis points. Positive values favor splitting. Negative values favor retries.
Session	0 bp	5 bp	20 bp	35 bp
Nov 23	+0.639	+0.580	+0.403	+0.226
Nov 24	+0.618	+0.548	+0.340	+0.132
Nov 25	+0.530	+0.443	+0.181	-0.081
Nov 27	+0.726	+0.666	+0.486	+0.307
Nov 30	+0.488	+0.435	+0.274	+0.113
Dec 1	+0.469	+0.399	+0.190	-0.019
Dec 2	+0.556	+0.504	+0.349	+0.195
Dec 3	+0.389	+0.254	-0.150	-0.553
Dec 4	+0.406	+0.157	-0.591	-1.340
November 30. On the first evaluation day, retries completed 253 more orders at half depth. Splitting still cost 0.113 bps less at the highest penalty.

December 4. At half depth, retries completed 1,256 of 2,339 orders and splitting completed 724. Retries left 76.79 shares unfilled per order on average, compared with 126.68 for splitting. Both strategies reached 10 seconds at the 95th percentile among completed orders. The smaller remaining quantity made retries less sensitive to the penalty. Increasing it from 5 to 20 bps moved the cost difference from +0.157 to −0.591 bps.
What changed for 100-share orders?
At full depth, both strategies finished every order in all nine sessions. No shares remained to penalize. Fixed splitting saved 0.041–0.238 bps in mean cost, depending on the date.
<details>
<summary>100-share completion counts and mean costs at full depth</summary>Session	Completed by each policy	Retries (bps)	Split (bps)	Split savings (bps)
Nov 23	2,338 / 2,338	1.248	1.052	0.196
Nov 24	2,338 / 2,338	1.261	1.121	0.140
Nov 25	2,339 / 2,339	1.326	1.195	0.132
Nov 27	1,258 / 1,258	1.100	0.861	0.238
Nov 30	2,338 / 2,338	1.027	0.986	0.041
Dec 1	2,338 / 2,338	0.919	0.841	0.078
Dec 2	2,338 / 2,338	0.955	0.784	0.171
Dec 3	2,338 / 2,338	1.022	0.857	0.164
Dec 4	2,339 / 2,339	1.449	1.248	0.201
Savings use the simulator’s reported differences before rounding the individual costs. On November 24 and 30, the 95th-percentile completion time was 50 ms for retries and 10 seconds for splitting. The November 30 cost interval for splitting versus single-attempt buy-now included zero (−0.119 to +0.038 bps).
</details>Completion speed and modeled delay
For 1,000-share orders on November 27 and 30, the 95th-percentile completion time at full depth was 5.025 seconds for retries and 10 seconds for splitting. At half depth, both reached 10 seconds.

On November 25, increasing the modeled delay from 50 to 250 ms changed the full-depth completion gap from 1.2 to 1.0 pp. At half depth, the gap rounded to 14.7 pp at both delays. In this session, the depth assumption had the larger effect on completion.
Historical controls
Equal-retry check
The June 21, 2012 GOOG replay used the level-10 LOBSTER sample. Of 2,338 simulated 1,000-share orders, a single immediate attempt completed 754. With the same two retries, immediate buying completed 1,887 and depth-first execution completed 1,886. Matching the schedules showed that the additional attempts explained nearly all of the earlier improvement in this replay.

At full depth, fixed splitting completed 1,486 orders, giving retries a 17.2 pp completion advantage. The estimated all-order cost ranking reversed at a penalty of roughly 31 bps per unfilled share. For 100 shares, both policies completed all 2,338 orders and splitting cost 0.126 bps less.
Earlier cross-stock experiments
The June 21, 2012 LOBSTER replay also compared buying once with fixed splitting for 1,000 shares. Splitting increased completion counts from 1,834 to 2,153 for Amazon and from 1,410 to 2,137 for Apple. Intel had 2,338 completions with either strategy, and splitting increased its 95th-percentile cost from 1.874 to 4.289 bps. The repository includes JSON reports for these experiments, the depth-first comparison, and the equal-retry control.
Metrics and inference
- Completion rate measures the fraction of orders fully filled by the deadline. Filled % measures the fraction of requested shares purchased, including partial fills. Unfilled is the average number of shares remaining per order.
- Mean and P95 execution cost summarize completed orders. Cost compares the quantity-weighted fill price with the bid–ask midpoint at arrival. P95 time is the 95th percentile of completion time among finished orders.
- All-order cost includes incomplete orders. The deadline ask is a valuation assumption for remaining shares. The simulator applies penalties of 0, 5, 20 and 35 bps to the unfilled portion only.
- Paired Δ in the standard report compares cost with single-attempt buy-now on windows where both policies completed. The standard report also estimates within-session intervals against buy-now.
- Paired depth intervals from compare_depth.py estimate how much the retries-versus-split completion gap changes when usable depth is halved. Direct intervals for the gap at each individual depth and for the all-order cost difference are still pending.
Reproduce the results
Data
- 2012 baseline. Download the LOBSTER level-10 GOOG sample for June 21, 2012. Keep the ZIP intact.
- 2026 sessions. Export one GOOG CSV per date from Databento using Nasdaq TotalView-ITCH (XNAS.ITCH), schema MBP-10, and decimal prices. Include receive timestamps (ts_recv) in ISO 8601 UTC or integer nanoseconds, instrument_id, and all ten levels of bid and ask prices and sizes.
- Session hours. Use 14:30–21:00 UTC for regular sessions and 14:30–18:00 UTC for November 27. Receive times determine when quotes become visible.
Obtain raw data separately from the providers. Run the commands from the project root with the inputs beside execution.py, or supply their paths directly. Use new output directories to preserve earlier runs.
Historical baseline and early-close pilot
python execution.py LOBSTER_SampleFile_GOOG_2012-06-21_10.zip --sizes 100 1000 --output results/google-baseline
python execution.py xnas-itch-20261127.mbp-10.csv --sizes 100 1000 --deadline-ms 10000 --latency-ms 50 --depth-pct 100 --output results/google-2026-11-27-pilot
python execution.py xnas-itch-20261127.mbp-10.csv --sizes 1000 --deadline-ms 10000 --latency-ms 50 --depth-pct 50 --output results/google-2026-11-27-depth-only
Full session and paired depth comparison
python execution.py xnas-itch-20261204.mbp-10.csv --sizes 100 1000 --deadline-ms 10000 --latency-ms 50 --depth-pct 100 --output results/dec04-full
python execution.py xnas-itch-20261204.mbp-10.csv --sizes 1000 --deadline-ms 10000 --latency-ms 50 --depth-pct 50 --output results/dec04-half
python compare_depth.py results/dec04-full/orders.csv results/dec04-half/orders.csv
For the other dates, substitute the matching CSV and change the output paths in all three commands. To reproduce the November 25 latency-only and combined stress scenarios, use --latency-ms 250 at 100% and 50% depth respectively. Run python execution.py --help for all settings.

Each replay saves summary.json with settings, aggregate metrics and timings, plus orders.csv with individual simulated outcomes. Pass both order files from the same session to compare_depth.py. If you renamed them, use their current paths.
Runtime
One local November 27 full-depth run loaded 1,680,206 quotes in 43.443 seconds and replayed 12,580 policy trials in 0.293 seconds. Loading and parsing accounted for most of the elapsed time in that run.
Limitations and next evaluation
The simulator deducts shares already consumed at the same price within each order. This prevents double counting but can understate replenishment. Hidden liquidity, routing and market response to the simulated order are outside the model. The nine recent sessions cover GOOG only. The 2026 MSFT comparison remains open.
- Quantify direct uncertainty. Resample matched windows in time blocks to estimate completion differences at each depth and all-order cost differences at each penalty.
- Audit replenishment. Check whether strategy rankings change when newly displayed shares at previously consumed prices become available.
- Validate fills. Measuring live fill accuracy requires recorded executions matched by arrival time, size, policy and deadline. Use validate_fills.py with matching cost conventions and recorded columns dataset,arrival_ms,size,policy,filled,cost_bps.
Next research question
Can we identify market conditions in advance that indicate when retries become preferable to fixed splitting?

The proposed rule would use only information observable at order arrival, such as the spread, displayed shares near the best ask relative to order size, and quote activity over the previous minute. The simulated depth haircut is a stress setting and would be excluded from the predictors.
1. Choose a completion target and an unfilled-share penalty before evaluation. Among policies expected to meet the target, select the one with the lower estimated all-order cost. Specify a fallback for windows where neither qualifies.
2. Develop the rule using these nine GOOG sessions. Freeze the features and thresholds before evaluating it on unseen GOOG dates and MSFT.
3. Compare the rule with always retrying and always splitting on identical windows. Report completion, mean shares remaining, P95 time, all-order cost and fallback frequency by date and order size.
The current results motivate this test. The rule’s predictive performance remains unmeasured.