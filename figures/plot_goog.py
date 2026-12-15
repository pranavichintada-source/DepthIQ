"""Regenerate the two-panel figure with Python and Matplotlib using the reported GOOG aggregates."""
from pathlib import Path
import csv
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from matplotlib.colors import to_rgb

folder = Path(__file__).resolve().parent
with (folder / "goog_sessions.csv").open(encoding="utf-8") as source:
    sessions = list(csv.DictReader(source))

ink, muted, blue, orange = "#142D43", "#465E70", "#11679D", "#AF4D12"
plt.rcParams.update({"font.family": "DejaVu Sans", "text.color": ink, "font.size": 12})
fig = plt.figure(figsize=(13, 7.5), facecolor="white")
fig.text(.045, .93, "GOOG   /   NASDAQ TOTALVIEW     •     NOV 23 – DEC 4, 2026", color=blue, weight="bold", size=11)
fig.text(.045, .859, "Halving depth widened the completion gap in favor of retries", weight="bold", size=21)
fig.text(.045, .806, "1,000 shares per order     /     10-second deadline     /     50 ms delay     /     19,964 matched windows", color=muted)
fig.text(.045, .73, "Increase in the completion gap", weight="bold", size=15)
fig.text(.045, .686, "Half depth minus full depth, percentage points", color=muted, size=11)
fig.text(.58, .73, "Cost difference at half depth", weight="bold", size=15)
fig.text(.58, .686, "Retries minus split, in bps, by unfilled-share penalty", color=muted, size=11)
left = fig.add_axes([.128, .209, .337, .411])
right = fig.add_axes([.58, .209, .375, .411])
for ax in [left, right]:
    ax.set_ylim(8.5, -.5)
    ax.set_yticks([])
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0, colors=muted, labelsize=11, pad=6)
    ax.xaxis.tick_top()
left.set_xlim(0, 25)
left.set_xticks(range(0, 26, 5))
left.grid(axis="x", color="#DFE6ED")
left.axvline(0, color=muted, lw=1.3)
right.set_xlim(-.5, 3.5)
penalties = [0, 5, 20, 35]
right.set_xticks(range(4), [f"{p} bp" for p in penalties])
for i, row in enumerate(sessions):
    left.text(-.245, i, row["session"], transform=left.get_yaxis_transform(), va="center", size=11)
    effect = float(row["change_pp"])
    low, high = float(row["low_pp"]), float(row["high_pp"])
    left.errorbar(effect, i, xerr=[[effect-low], [high-effect]], fmt="o", color=blue,
                  capsize=4, markersize=7, lw=2.2)
    left.text(1.045, i, f"+{effect:.2f}", transform=left.get_yaxis_transform(),
              va="center", weight="bold", size=11)
    for j, penalty in enumerate(penalties):
        cost = float(row[f"cost_gap_{penalty}_bps"])
        hue = blue if cost < 0 else orange
        intensity = .10 + .90 * min(abs(cost) / 1.34, 1) ** .74
        shade = tuple(1 - intensity * (1 - channel) for channel in to_rgb(hue))
        right.add_patch(Rectangle((j-.5, i-.5), 1, 1, facecolor=shade, edgecolor="white", lw=2))
        right.text(j, i, f"{cost:+.3f}", ha="center", va="center", size=11,
                   color="white" if intensity > .72 else ink, weight="bold" if cost < 0 else "normal")
for ax in (left, right):
    ax.axhline(3.5, color=muted, lw=1, clip_on=False)
fig.text(.045, .158, "Whiskers show 95% within-session bootstrap intervals.", size=10.5, color=muted)
fig.text(.58, .158, "−  Retries cheaper", size=11, color=blue, weight="bold")
fig.text(.77, .158, "+  Split cheaper", size=11, color=orange, weight="bold")
fig.text(.045, .093, "The completion gap is the full-order completion rate for retries minus that for fixed splitting.", size=11)
fig.text(.045, .052, "The divider separates the pilot from the five evaluation dates. Nov 27 was an early close. Source: GOOG replay results.", size=10, color=muted)
fig.savefig(folder / "goog-execution.png", dpi=190)
