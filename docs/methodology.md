# Methodology

[Back to README](../README.md)

## Experimental design

The main comparison uses the following parameters.

| Parameter | Specification |
| --- | --- |
| Primary instrument | Alphabet Inc. Class C (GOOG) |
| Replication instrument | Microsoft Corporation (MSFT) |
| Exchange | Nasdaq |
| Dataset | Nasdaq TotalView-ITCH |
| Schema | MBP-10 |
| Primary order size | 1,000 shares |
| Secondary order size | 100 shares |
| Execution deadline | 10 seconds |
| Baseline modeled delay | 50 ms |
| Extended modeled delay | 250 ms for the November 25 GOOG sensitivity check |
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

## Metrics and inference

### Completion and fill metrics

- **Completion rate** measures the fraction of orders filled entirely by the deadline.
- **Filled %** measures the fraction of requested shares purchased, including partial fills.
- **Unfilled** reports the average number of shares remaining per order.
- **P95 completion time** is the 95th percentile of execution time among completed orders.

### Execution cost

Execution cost measures the quantity-weighted fill price relative to the bid–ask midpoint at arrival.

$$
C_{\text{execution}} =
10{,}000 \left(\frac{P_{\text{VWAP}}}{M_0}-1\right)
$$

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

- $C_{\text{marked}}$ is the order cost after valuing remaining shares at the deadline's best displayed ask, including applicable modeled fees.
- $p$ is the assumed penalty in basis points per unfilled share.
- $Q_{\text{unfilled}}$ is the remaining quantity.
- $Q_{\text{requested}}$ is the original order quantity.

The reported sensitivity uses penalties of **0, 5, 20 and 35 bps**.

### Paired comparisons

Let $G(d)$ denote the completion advantage of retries at usable depth $d$.

$$
G(d) =
100\left(
P_{\text{retries}}(d) -
P_{\text{split}}(d)
\right)
$$

Here, each probability is estimated using the fraction of matched orders completed by the deadline.

Subtracting the full-depth gap from the half-depth gap gives the change in advantage.

$$
\Delta G = G(50\%) - G(100\%)
$$

A positive value indicates that the completion advantage of retries increased when available depth was reduced.

### Statistical inference

The simulator uses an intraday block bootstrap to estimate uncertainty while preserving short-term dependence between nearby order windows.

- The standard report’s **paired Δ** compares cost with single-attempt buy-now on windows where both policies completed.
- For **paired depth intervals**, `compare_depth.py` estimates how much the retries-versus-split completion gap changes when usable depth is halved.
- The bootstrap resamples five-minute blocks within each session to estimate **95% confidence intervals**.

Direct paired intervals for the completion gap at each individual depth and for the all-order cost difference remain future work.

## Limitations

The simulator deducts shares previously consumed at the same price within an order. This prevents double counting but can understate replenishment when new shares arrive at that price.

The current model excludes several features of live execution.

- Hidden liquidity.
- Multi-venue order routing.
- Market response to simulated orders.
- Dynamic replenishment beyond the existing fill assumptions.

The 2026 sample covers two stocks on nine shared trading dates. The ten displayed Nasdaq levels capture only part of the available liquidity. A fixed share count also represents different dollar amounts across the two stocks. The historical cross-stock experiments share one trading date.

The confidence intervals quantify within-session uncertainty. Generalization across future trading dates, instruments and market regimes requires additional evaluation.

Measuring live fill accuracy requires matched execution records.

## Matched replay design

For each stock, sum shares across the ten ask levels visible at arrival. Multiply by 0.25, 0.5, 1, 1.5, 2 or 3 and round to the nearest share, ties up, with a minimum of one share. Fix that quantity before applying either depth setting. Reuse the three scheduled attempts for retries and splitting. The control requests 1,000 shares on those same windows. Fees are zero.

The 10-second UTC grid starts ten seconds after the open and excludes deadlines at the close. Each stock must have a valid book throughout the window and data through its deadline. The snapshot audit’s one-second freshness filter does not apply. The replay summarizes each date first and then averages dates equally, including the early close.

The penalty applies to each order’s unfilled fraction. P95 times cover completed orders only. The daily five-minute block intervals estimate within-stock changes only. There is no direct test of differences between stocks or correction for multiple comparisons.
