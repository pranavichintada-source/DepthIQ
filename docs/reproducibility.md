# Reproduction guide

[Back to README](../README.md)

## Reproduce the results

### Data sources

| Source | Dataset | Purpose |
| --- | --- | --- |
| [LOBSTER](https://php.lobsterdata.com/info/DataSamples.php) | Level-10 order book | Historical baseline and cross-stock experiments |
| [Databento](https://databento.com/) | Nasdaq TotalView-ITCH MBP-10 | GOOG evaluation and MSFT replication |

### Data requirements

For the 2012 baseline, download the level-10 GOOG sample for June 21, 2012 and keep the ZIP intact.

For the 2026 sessions, export one CSV per instrument and trading date using the following settings.

| Setting | Value |
| --- | --- |
| Dataset | Nasdaq TotalView-ITCH |
| Dataset identifier | `XNAS.ITCH` |
| Schema | `MBP-10` |
| Instrument | GOOG or MSFT, one per file |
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

### MSFT replication and liquidity audit

For the audit, use decimal-price CSVs with UTC ISO 8601 receive timestamps ending in `Z`. Name the files `xnas-itch-YYYYMMDD.mbp-10.csv` for GOOG and `MSFT xnas-itch-YYYYMMDD.mbp-10.csv` for MSFT. Keep the space after MSFT.

```bash
python execution.py "MSFT xnas-itch-20261204.mbp-10.csv" --sizes 100 1000 --deadline-ms 10000 --latency-ms 50 --depth-pct 100 --output results/msft-dec04-full
python execution.py "MSFT xnas-itch-20261204.mbp-10.csv" --sizes 1000 --deadline-ms 10000 --latency-ms 50 --depth-pct 50 --output results/msft-dec04-half
python compare_depth.py results/msft-dec04-full/orders.csv results/msft-dec04-half/orders.csv
```

To regenerate the [session and half-hour summaries](../results/liquidity/) from all 18 raw CSVs, run the following command. It replaces the nine daily summary files.

```bash
python analyze_liquidity.py --all
```

### Regenerate the research visualizations

Both plots use Matplotlib and the committed aggregate results. You can regenerate them without downloading order books.

```bash
python -m pip install matplotlib
python figures/plot_goog.py
python plot_liquidity.py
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
| `analyze_liquidity.py` | Match GOOG and MSFT snapshots at arrival and after 50 ms |
| `results/liquidity/` | Nine CSVs of session and half-hour liquidity statistics |
| `plot_liquidity.py` | Regenerate `figures/liquidity.png` from the nine summaries |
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

One local November 27 GOOG full-depth replay produced the following measurements.

| Metric | Result |
| --- | ---: |
| Order-book quotes | 1,680,206 |
| Simulated policy trials | 12,580 |
| Data loading time | 43.443 seconds |
| Replay time | 0.293 seconds |

Loading and parsing accounted for most of the elapsed time in this run.

## References

- [Databento — Historical Market Data](https://databento.com/)
- [LOBSTER — Limit Order Book Data Samples](https://php.lobsterdata.com/info/DataSamples.php)

## Matched order sizing

Place all 18 input CSVs in the repository root using the filenames above. Run from the root with Python 3.10 or newer.

```bash
python normalized_replay.py
python figures/plot_normalized.py
```

The replay uses the standard library and local simulator modules. It caches daily JSON summaries and writes report.md, metrics.csv and depth_effects.csv under results/normalized. Rerunning reuses matching checkpoints. Only the plot requires Matplotlib. It reads the committed report, so the plot can be rebuilt without raw inputs.
