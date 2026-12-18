"""Kemper County case-study exhibits built from public reporting (see README sources).

Builds:
  charts/08_kemper_map.png       where the project sat, and how far the technology travelled
  charts/09_kemper_cost_schedule.png  cost estimates and target in-service dates over time
Requires data/us-states.json (public GeoJSON of US state outlines, see README).
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, FancyArrowPatch

ROOT = Path(__file__).resolve().parents[1]
CH = ROOT / "charts"
BLUE, ORANGE, INK, INK2, GRID = "#257de0", "#f47230", "#191919", "#666666", "#e6e6e6"
LAND, MS_FILL, WATER = "#ecebe7", "#fbe3d6", "#ffffff"

plt.rcParams.update({"font.family": "DejaVu Sans", "figure.facecolor": "white"})

# --------------------------------------------------------------- Map
states = json.loads((ROOT / "data" / "us-states.json").read_text())["features"]
fig = plt.figure(figsize=(7.4, 7.0), dpi=150)
ax = fig.add_axes([0.0, 0.0, 1.0, 0.86])
fig.text(0.04, 0.965, "From a ~6\u20137 MW test unit to a 524 MW plant", fontsize=17, fontweight="bold", color=INK, va="top")
fig.text(0.04, 0.915, "Kemper County Energy Facility and its backstory", fontsize=12.5, color=INK2, va="top")
lon0, lon1, lat0, lat1 = -95.2, -80.0, 25.0, 35.4
for f in states:
    g = f["geometry"]
    polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
    for poly in polys:
        ring = poly[0]
        fc = MS_FILL if f["properties"]["name"] == "Mississippi" else LAND
        ax.add_patch(Polygon(ring, closed=True, facecolor=fc, edgecolor="#bdbab2", linewidth=0.8))
ax.set_xlim(lon0, lon1); ax.set_ylim(lat0, lat1)
ax.set_aspect(1 / 0.85)  # ~cos(31.5 deg)
ax.axis("off")

pts = {
    "kemper": (-88.759, 32.651), "meridian": (-88.703, 32.364), "gulfport": (-89.093, 30.367),
    "wilsonville": (-86.483, 33.233), "orlando": (-81.17, 28.48),
}
ax.scatter(*pts["kemper"], s=260, color=ORANGE, edgecolor="white", linewidth=2.5, zorder=5)
ax.scatter(*pts["wilsonville"], s=150, color=BLUE, edgecolor="white", linewidth=2, zorder=5)
ax.scatter(*pts["orlando"], s=110, color="#8c8577", edgecolor="white", linewidth=2, zorder=5)
for k in ("meridian", "gulfport"):
    ax.scatter(*pts[k], s=40, color=INK2, zorder=5)

def label(xy, text, dx, dy, ha="left", bold=False, color=INK, size=12):
    ax.text(xy[0] + dx, xy[1] + dy, text, ha=ha, va="center", fontsize=size, color=color,
            fontweight="bold" if bold else "normal", zorder=6)

label(pts["kemper"], "Kemper County plant", -0.35, 0.55, ha="right", bold=True)
label(pts["kemper"], "524 MW on syngas", -0.35, 0.22, ha="right", color=INK2, size=11)
label(pts["kemper"], "(582 MW peak)", -0.35, -0.08, ha="right", color=INK2, size=11)
label(pts["meridian"], "Meridian (~30 mi)", -0.22, -0.3, ha="right", size=10.5, color=INK2)
label(pts["gulfport"], "Mississippi Power HQ,\nGulfport", 0.2, -0.45, size=10.5, color=INK2)
label(pts["wilsonville"], "TRIG test plant", 0.25, 0.42, bold=True)
label(pts["wilsonville"], "Wilsonville, AL \u00b7 ~6\u20137 MW", 0.25, 0.1, color=INK2, size=11)
label(pts["orlando"], "Original site (2006)", 0.0, -0.55, ha="right", bold=True)
label(pts["orlando"], "Orlando, FL \u00b7 moved Dec 2008", 0.0, -0.88, ha="right", color=INK2, size=11)

ax.add_patch(FancyArrowPatch(pts["wilsonville"], (pts["kemper"][0] + 0.18, pts["kemper"][1] + 0.05),
                             connectionstyle="arc3,rad=0.25", arrowstyle="-|>", mutation_scale=18,
                             color=BLUE, linewidth=2.2, zorder=4))
ax.text(-87.75, 33.75, "~75\u201390\u00d7 scale-up\nin one step", ha="center", fontsize=11.5, color=BLUE, fontweight="bold")
ax.add_patch(FancyArrowPatch(pts["orlando"], (pts["kemper"][0] + 0.25, pts["kemper"][1] - 0.15),
                             connectionstyle="arc3,rad=0.28", arrowstyle="-|>", mutation_scale=16,
                             color="#8c8577", linewidth=1.6, linestyle=(0, (4, 3)), zorder=4))
ax.text(lon0 + 0.3, lat0 + 0.25, "State outlines: PublicaMundi us-states GeoJSON. Locations approximate.",
        fontsize=8.5, color=INK2)
fig.savefig(CH / "08_kemper_map.png")
plt.close(fig)

# --------------------------------------------------------------- Cost & schedule
cost = [("2010", 2.40), ("Mar 2014", 4.44), ("Sep 2015", 5.11), ("Jun 2017", 5.95)]
# Successive target in-service dates reported publicly (decimal years)
targets = [("Original target", 2014.37, "May 2014"), ("2013 slip", 2015.0, "into 2015"),
           ("Late 2015", 2016.25, "1st half 2016"), ("2016", 2016.83, "Oct 2016"),
           ("Early 2017", 2017.2, "mid-Mar 2017"), ("May 2017", 2017.4, "end May 2017")]
fig, (a1, a2) = plt.subplots(1, 2, figsize=(12, 5.6), dpi=150, gridspec_kw={"width_ratios": [1, 1.15]})
fig.subplots_adjust(left=0.06, right=0.97, top=0.78, bottom=0.14, wspace=0.28)
fig.text(0.04, 0.95, "Kemper: the cost kept rising and the finish line kept moving", fontsize=19, fontweight="bold", color=INK, va="top")
fig.text(0.04, 0.885, "Cost estimates from Southern Company SEC filings, and successive target in-service dates; gasifier suspended June 2017",
         fontsize=12.5, color=INK2, va="top")
yrs = [c[0] for c in cost]; vals = [c[1] for c in cost]
a1.bar(yrs, vals, color=["#8c8577"] * 3 + [ORANGE], width=0.6)
a1.text(-0.4, 7.9, "Total project incl. mine, CO\u2082 pipeline, AFUDC:\n\\$2.97B (2010) \u2192 \\$7.38B (Jun 2017)", fontsize=11, color=INK2, va="top")
for i, v in enumerate(vals):
    a1.text(i, v + 0.15, f"${v:.2f}B", ha="center", fontsize=12, color=INK)
a1.set_title("Plant subject to the cost cap ($B)", loc="left", fontsize=13, color=INK, fontweight="bold")
a1.set_ylim(0, 8.6); a1.spines[["top", "right"]].set_visible(False)
a1.yaxis.grid(True, color=GRID); a1.set_axisbelow(True); a1.tick_params(colors=INK2)
for i, (lab, t, txt) in enumerate(targets):
    a2.scatter(t, i, s=90, color=BLUE, zorder=3)
    a2.text(t - 0.08, i, txt, ha="right", va="center", fontsize=11.5, color=INK)
a2.scatter(2017.49, len(targets), s=160, marker="X", color=ORANGE, zorder=3)
a2.text(2017.33, len(targets), "Jun 2017: coal side suspended", ha="right", va="center", fontsize=11.5, color=ORANGE, fontweight="bold")
a2.plot([t for _, t, _ in targets], range(len(targets)), color=BLUE, lw=1.5, alpha=0.5)
a2.set_yticks([]); a2.set_ylim(-0.7, len(targets) + 0.7); a2.invert_yaxis()
a2.set_xlim(2012.3, 2017.9); a2.set_xticks([2013, 2014, 2015, 2016, 2017])
a2.set_title("Target in-service date, as reported over time", loc="left", fontsize=13, color=INK, fontweight="bold")
a2.spines[["top", "right", "left"]].set_visible(False); a2.tick_params(colors=INK2)
a2.xaxis.grid(True, color=GRID); a2.set_axisbelow(True)
fig.text(0.04, 0.03, "Sources: Southern Company 10-Q filings (2014\u20132017); DOE/NETL; MIT CCS database; POWER Magazine; Industrial Info Resources.",
         fontsize=9.5, color=INK2)
fig.savefig(CH / "09_kemper_cost_schedule.png")
plt.close(fig)
print("Kemper exhibits written")
