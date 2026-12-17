# Does relative order size change the result?

9 dates, 19,962 of 19,962 scheduled windows matched (100.00%).
Each date has equal weight below. Gaps are retries minus splitting in percentage points. Change is half depth minus full depth. Positive changes mean the retries lead grew.

```text
Order size       GOOG change    MSFT change    GOOG up and MSFT down
1000 shares         +13.85         -10.89         9/9 dates
25%                  +0.20          +1.11         0/9 dates
50%                  +4.15          +8.76         0/9 dates
100%                +13.95          +6.29         0/9 dates
150%                -20.29         -18.24         0/9 dates
200%                -17.74         -14.73         0/9 dates
300%                 -2.32          -3.05         0/9 dates
```

The last column counts dates with the original directional pattern. A smaller difference at matched ratios is descriptive evidence only. The 1,000-share control uses the same common windows as the ratio tests.

## Daily averages by stock and scenario

Completion is the percentage of whole orders filled. Cost is retries minus split in bps. Negative costs favor retries. The penalty applies to the remaining fraction of each order.

| Stock | Size | Depth | Retry completion | Split completion | Gap (pp) | Cost 0 | Cost 5 | Cost 20 | Cost 35 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| GOOG | 1000 shares | 100% | 99.93% | 99.30% | +0.63 | +0.708 | +0.705 | +0.698 | +0.691 |
| GOOG | 1000 shares | 50% | 87.29% | 72.81% | +14.48 | +0.536 | +0.443 | +0.165 | -0.114 |
| GOOG | 25% | 100% | 100.00% | 99.93% | +0.07 | +0.333 | +0.332 | +0.331 | +0.330 |
| GOOG | 25% | 50% | 99.99% | 99.72% | +0.27 | +0.544 | +0.541 | +0.535 | +0.528 |
| GOOG | 50% | 100% | 99.99% | 99.72% | +0.27 | +0.543 | +0.541 | +0.534 | +0.527 |
| GOOG | 50% | 50% | 99.91% | 95.50% | +4.42 | +0.931 | +0.910 | +0.847 | +0.784 |
| GOOG | 100% | 100% | 99.91% | 95.57% | +4.35 | +0.935 | +0.914 | +0.853 | +0.791 |
| GOOG | 100% | 50% | 48.91% | 30.62% | +18.30 | +0.320 | +0.094 | -0.584 | -1.262 |
| GOOG | 150% | 100% | 85.87% | 63.17% | +22.70 | +0.494 | +0.333 | -0.149 | -0.632 |
| GOOG | 150% | 50% | 8.22% | 5.82% | +2.41 | +0.042 | +0.007 | -0.100 | -0.206 |
| GOOG | 200% | 100% | 49.14% | 30.77% | +18.37 | +0.322 | +0.095 | -0.585 | -1.264 |
| GOOG | 200% | 50% | 1.74% | 1.11% | +0.63 | +0.011 | -0.000 | -0.033 | -0.066 |
| GOOG | 300% | 100% | 8.34% | 5.89% | +2.45 | +0.043 | +0.007 | -0.101 | -0.209 |
| GOOG | 300% | 50% | 0.39% | 0.26% | +0.12 | +0.003 | -0.001 | -0.014 | -0.027 |
| MSFT | 1000 shares | 100% | 28.21% | 15.85% | +12.36 | +0.204 | +0.040 | -0.451 | -0.943 |
| MSFT | 1000 shares | 50% | 3.49% | 2.02% | +1.47 | +0.042 | -0.001 | -0.129 | -0.257 |
| MSFT | 25% | 100% | 100.00% | 99.66% | +0.33 | +0.344 | +0.340 | +0.328 | +0.316 |
| MSFT | 25% | 50% | 99.99% | 98.55% | +1.44 | +0.665 | +0.652 | +0.614 | +0.575 |
| MSFT | 50% | 100% | 99.99% | 98.65% | +1.34 | +0.659 | +0.647 | +0.610 | +0.574 |
| MSFT | 50% | 50% | 99.78% | 89.69% | +10.09 | +1.074 | +1.002 | +0.786 | +0.570 |
| MSFT | 100% | 100% | 99.81% | 90.31% | +9.50 | +1.112 | +1.044 | +0.842 | +0.640 |
| MSFT | 100% | 50% | 50.84% | 35.05% | +15.79 | +0.358 | +0.123 | -0.581 | -1.285 |
| MSFT | 150% | 100% | 83.50% | 61.90% | +21.59 | +0.585 | +0.383 | -0.224 | -0.832 |
| MSFT | 150% | 50% | 14.63% | 11.27% | +3.36 | +0.063 | +0.021 | -0.106 | -0.233 |
| MSFT | 200% | 100% | 52.26% | 35.99% | +16.27 | +0.370 | +0.134 | -0.575 | -1.284 |
| MSFT | 200% | 50% | 5.56% | 4.01% | +1.55 | +0.028 | +0.004 | -0.069 | -0.142 |
| MSFT | 300% | 100% | 15.40% | 11.99% | +3.42 | +0.067 | +0.023 | -0.108 | -0.239 |
| MSFT | 300% | 50% | 1.40% | 1.03% | +0.36 | +0.011 | -0.001 | -0.038 | -0.074 |

## Method and coverage

Size is a percentage of the ten displayed ask levels at arrival, rounded to the nearest share (ties up, minimum one). Size stays fixed across policies and depth assumptions. Each policy attempts purchases at 50, 5,025 and 10,000 ms. No added fees. This is a historical simulation. The ratios were chosen after inspecting these stocks.

The UTC grid excludes the open and windows ending at the close. Both stocks must have valid books throughout the window and data through its deadline. There is no one-second freshness cutoff in this replay. Counts can differ from the snapshot audit and the original single-stock runs.

| Date | Scheduled | GOOG valid | MSFT valid | Matched |
|---|---:|---:|---:|---:|
| 20261123 | 2338 | 2338 | 2338 | 2338 |
| 20261124 | 2338 | 2338 | 2338 | 2338 |
| 20261125 | 2338 | 2338 | 2338 | 2338 |
| 20261127 | 1258 | 1258 | 1258 | 1258 |
| 20261130 | 2338 | 2338 | 2338 | 2338 |
| 20261201 | 2338 | 2338 | 2338 | 2338 |
| 20261202 | 2338 | 2338 | 2338 | 2338 |
| 20261203 | 2338 | 2338 | 2338 | 2338 |
| 20261204 | 2338 | 2338 | 2338 | 2338 |

[Daily metrics](metrics.csv) include mean shares left, mean remaining percentage, aggregate share fill and P95 time in ms among completed orders (blank when none completed). [Depth effects](depth_effects.csv) include per-stock 95% intervals for the change from paired five-minute blocks within each date. They do not test differences between stocks. No multiple-testing correction.
