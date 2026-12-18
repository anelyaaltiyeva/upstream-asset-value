"""Builds every exhibit in /charts and writes /outputs/results.json."""
import json
import sys
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

sys.path.insert(0, str(Path(__file__).parent))
from field_model import (BASE, run, sensitivities, schedule_slip, efficiency_test,
                         toucan, opportunity_hopper, lifecycle_phases, point_forward_npv)

ROOT = Path(__file__).resolve().parents[1]
CH = ROOT / "charts"
OUT = ROOT / "outputs"
CH.mkdir(exist_ok=True)
OUT.mkdir(exist_ok=True)

# Palette (validated default slots) and text inks
BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
INK, INK2, GRID, NEUTRAL = "#191919", "#666666", "#e6e6e6", "#a3a3a3"
SURFACE = "#ffffff"
FOOT = "Illustrative offshore field model (real 2026 $, 10% discount rate). Source code: model/field_model.py"

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 13, "axes.edgecolor": GRID,
    "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": False,
    "figure.facecolor": SURFACE, "axes.facecolor": SURFACE, "savefig.facecolor": SURFACE,
})


def frame(title, subtitle, size=(12, 6.75)):
    fig = plt.figure(figsize=size, dpi=150)
    fig.text(0.05, 0.94, title, fontsize=20, fontweight="bold", color=INK, va="top")
    fig.text(0.05, 0.875, subtitle, fontsize=13, color=INK2, va="top")
    fig.text(0.05, 0.03, FOOT, fontsize=10, color=INK2)
    return fig


def save(fig, name):
    fig.savefig(CH / name)
    plt.close(fig)


r = run(BASE)
results = {}

# ---------------------------------------------------------------- 1. Value waterfall
steps = [("Revenue", r.revenue.sum()), ("CAPEX", -r.capex.sum()), ("OPEX", -r.opex.sum()),
         ("ABEX", -r.abex.sum()), ("Tax", -r.tax.sum())]
fcf = r.fcf.sum()
fig = frame("Free cash flow is a big number minus another big number",
            f"Life-of-field, undiscounted ($B). Costs consume {1 - fcf / r.revenue.sum():.0%} of revenue, "
            "so small % changes swing value hard")
ax = fig.add_axes([0.07, 0.13, 0.9, 0.68])
level = 0.0
for i, (lab, v) in enumerate(steps):
    b = v / 1000
    bottom = level if b > 0 else level + b
    ax.bar(i, abs(b), bottom=bottom, color=BLUE if b > 0 else ORANGE, width=0.62)
    ax.text(i, bottom + abs(b) + 0.15, f"{'+' if b > 0 else '\u2212'}${abs(b):.1f}B", ha="center", color=INK, fontsize=13)
    level += b
ax.bar(len(steps), fcf / 1000, color=AQUA, width=0.62)
ax.text(len(steps), fcf / 1000 + 0.15, f"${fcf / 1000:.1f}B", ha="center", color=INK, fontsize=13, fontweight="bold")
ax.set_xticks(range(len(steps) + 1), [s[0] for s in steps] + ["Free cash flow"])
ax.set_ylabel("$ billion")
ax.yaxis.grid(True, color=GRID); ax.set_axisbelow(True)
ax.set_ylim(0, r.revenue.sum() / 1000 * 1.12)
save(fig, "01_value_waterfall.png")
results["undiscounted"] = {k: round(abs(v), 1) for k, v in steps} | {"FCF": round(fcf, 1)}

# ---------------------------------------------------------------- 2. Lifecycle phases
phases = lifecycle_phases(r, BASE)
fig = frame("Six life stages, six different jobs for the asset manager",
            "Annual production (MMbbl) with development CAPEX; phase boundaries from the model")
ax = fig.add_axes([0.07, 0.13, 0.9, 0.62])
yrs = r.years[: r.cop_year + 3]
ax.bar(yrs, r.prod_mmbbl[: len(yrs)], color=BLUE, width=0.7, label="Production (MMbbl)")
ax.bar(yrs, -r.capex[: len(yrs)] / 100, color=ORANGE, width=0.7, label="CAPEX ($100M units, shown below axis)")
ax.axhline(0, color=INK2, lw=1)
top = r.prod_mmbbl.max() * 1.22
shade = ["#f4f4f4", "#ffffff"]
for i, (name, s, e) in enumerate(phases):
    ax.add_patch(Rectangle((s - 0.5, -9), e - s + 1, top + 9, color=shade[i % 2], zorder=-1))
    ax.text((s + e) / 2, top * 0.97, name.replace(" ", "\n", 1) if e - s < 2 else name,
            ha="center", va="top", fontsize=11, color=INK)
ax.set_xlim(-0.6, yrs[-1] + 0.6)
ax.set_ylim(-9, top)
ax.set_xlabel("Years from sanction")
ax.legend(loc="lower right", frameon=False, fontsize=11)
save(fig, "02_lifecycle_phases.png")
results["phases"] = phases

# ---------------------------------------------------------------- 3. Toucan plot
tc = toucan(r, BASE)
tx = np.array([t for t, _, _ in tc]); ty = np.array([v for _, v, _ in tc])
peak_i = int(ty.argmax())
neg = next(t for t, v, _ in tc if v < 0)
fig = frame("The \u201cToucan\u201d: value per remaining barrel peaks once CAPEX is sunk",
            "Point-forward NPV10 per barrel of remaining reserves ($/bbl), by year")
ax = fig.add_axes([0.08, 0.13, 0.88, 0.66])
clip = ty > -40
ax.plot(tx[clip], ty[clip], color=BLUE, lw=2.5)
ax.scatter(tx[clip], ty[clip], color=BLUE, s=36, zorder=3, edgecolor=SURFACE, linewidth=2)
ax.axhline(0, color=INK2, lw=1)
ax.yaxis.grid(True, color=GRID); ax.set_axisbelow(True)
ax.annotate(f"Sanction: ${ty[0]:.1f}/bbl", (tx[0], ty[0]), xytext=(tx[0] + 0.6, ty[0] - 9), color=INK, fontsize=12,
            arrowprops=dict(arrowstyle="-", color=INK2))
ax.annotate(f"Peak ${ty[peak_i]:.0f}/bbl (year {tx[peak_i]})", (tx[peak_i], ty[peak_i]),
            xytext=(tx[peak_i] + 1.5, ty[peak_i] + 4), color=INK, fontsize=12, arrowprops=dict(arrowstyle="-", color=INK2))
ax.annotate(f"Year {neg}: point-forward NPV turns negative,\nyet the field is still cash-positive until year {r.cop_year}",
            (neg, ty[tx == neg][0]), xytext=(neg - 8.5, -22), color=INK, fontsize=12,
            arrowprops=dict(arrowstyle="-", color=INK2))
ax.set_ylim(-40, ty.max() * 1.3)
ax.set_xlabel("Years from sanction"); ax.set_ylabel("$ per remaining barrel")
ax.set_xticks(range(0, int(tx[clip].max()) + 1, 2))
save(fig, "03_toucan_plot.png")
pf_first_oil = point_forward_npv(r, BASE, BASE.first_oil_year)
results["toucan"] = {"sanction": round(ty[0], 1), "peak": round(ty[peak_i], 1), "peak_year": int(tx[peak_i]),
                     "negative_from_year": int(neg), "cop_year": int(r.cop_year),
                     "npv_at_sanction": round(r.npv), "pf_npv_at_first_oil": round(pf_first_oil)}

# ---------------------------------------------------------------- 4. Tornado (5% sensitivities)
base_npv, rows = sensitivities()
fig = frame("A 5% move is never just 5%: oil price and CAPEX dominate value",
            f"Change in NPV10 from a favourable 5% move in each lever (base NPV10 ${base_npv:,.0f}M)")
ax = fig.add_axes([0.32, 0.13, 0.6, 0.67])
names = [n for n, _, _ in rows][::-1]; vals = [d for _, d, _ in rows][::-1]; pcts = [p for _, _, p in rows][::-1]
ax.barh(names, vals, color=[BLUE if i >= len(vals) - 2 else NEUTRAL for i in range(len(vals))], height=0.62)
for i, (v, p) in enumerate(zip(vals, pcts)):
    ax.text(v + 2, i, f"+${v:,.0f}M  (+{p:.0%})", va="center", color=INK, fontsize=12)
ax.set_xlim(0, max(vals) * 1.35)
ax.set_xlabel("\u0394 NPV10, $M")
ax.tick_params(axis="y", length=0, labelsize=12, labelcolor=INK)
ax.xaxis.grid(True, color=GRID); ax.set_axisbelow(True)
save(fig, "04_tornado_sensitivities.png")
results["sensitivities"] = {"base_npv": round(base_npv), "rows": [(n, round(d), round(p * 100, 1)) for n, d, p in rows]}

# ---------------------------------------------------------------- 5. Schedule
late_only, late_overrun = schedule_slip()
fig = frame("Schedule kills value faster than cost does",
            "NPV10 ($M): base case vs. first oil one year late, and late with the usual 10% CAPEX overrun")
ax = fig.add_axes([0.08, 0.13, 0.88, 0.66])
labels = ["Base case", "First oil +1 year", "+1 year and CAPEX +10%"]
vals = [base_npv, late_only, late_overrun]
ax.bar(labels, vals, color=[BLUE, ORANGE, ORANGE], width=0.55)
for i, v in enumerate(vals):
    tag = "" if i == 0 else f"  ({(v - base_npv) / base_npv:+.0%})"
    ax.text(i, v + 8, f"${v:,.0f}M{tag}", ha="center", color=INK, fontsize=13)
ax.yaxis.grid(True, color=GRID); ax.set_axisbelow(True)
ax.set_ylim(0, base_npv * 1.2)
ax.tick_params(axis="x", length=0, labelsize=13, labelcolor=INK)
save(fig, "05_schedule_risk.png")
results["schedule"] = {"late_1yr": round(late_only), "late_plus_overrun": round(late_overrun)}

# ---------------------------------------------------------------- 6. Efficiency insight
lo, hi = efficiency_test()
df = (1 + BASE.discount_rate) ** -(r.years + 0.5)
pv_rev = float((hi.revenue * df).sum())
d_npv = hi.npv - lo.npv
fig = frame("Uptime 85%\u219290%: small in revenue terms, big in NPV terms",
            "Same reserves recovered; higher uptime only brings barrels forward. Same \u0394 value, two denominators")
ax = fig.add_axes([0.08, 0.13, 0.88, 0.66])
labs = ["\u0394 value as % of PV revenue", "\u0394 value as % of NPV10 (85% case)"]
pv = [d_npv / pv_rev * 100, d_npv / lo.npv * 100]
ax.bar(labs, pv, color=[NEUTRAL, BLUE], width=0.5)
for i, v in enumerate(pv):
    ax.text(i, v + 0.6, f"{v:.1f}%", ha="center", color=INK, fontsize=15, fontweight="bold")
ax.text(0.5, max(pv) * 0.62, f"Both bars = +${d_npv:,.0f}M", ha="center", color=INK2, fontsize=13)
ax.set_ylim(0, max(pv) * 1.25)
ax.yaxis.grid(True, color=GRID); ax.set_axisbelow(True)
ax.tick_params(axis="x", length=0, labelsize=13, labelcolor=INK)
save(fig, "06_uptime_paradox.png")
results["uptime"] = {"npv_85": round(lo.npv), "npv_90": round(hi.npv), "d_npv": round(d_npv),
                     "pct_pv_revenue": round(d_npv / pv_rev * 100, 1), "pct_npv": round(d_npv / lo.npv * 100, 1),
                     "recovered_85": round(lo.prod_mmbbl.sum(), 1), "recovered_90": round(hi.prod_mmbbl.sum(), 1)}

# ---------------------------------------------------------------- 7. Opportunity hopper
opps = opportunity_hopper()
fig = frame("Opportunity hopper: chase the top-right first",
            "Ten candidate projects: \u0394 NPV10 ($M, modelled) vs. doability (1\u20135, analyst judgement)", size=(12, 7.5))
ax = fig.add_axes([0.08, 0.12, 0.88, 0.68])
for o in opps:
    good = o["d_npv"] > 25 and o["doability"] >= 3
    ax.scatter(o["doability"], o["d_npv"], s=150, color=BLUE if good else (ORANGE if o["d_npv"] < 0 else NEUTRAL),
               edgecolor=SURFACE, linewidth=2, zorder=3)
offsets = {"Topsides debottleneck (+10% capacity)": (-0.08, 5, "right"), "Vessel & logistics re-tender": (0.1, -2, "left"),
           "Infill well": (0.1, -2, "left"), "Nearby discovery tie-back": (-0.1, -2, "right"),
           "Uptime programme 90\u219293%": (0.0, 4, "center"), "Chemical & water-handling optimisation": (-0.15, -11, "center"),
           "Late-life gas lift": (-0.1, -2, "right"), "Campaign decommissioning (ABEX \u221215%)": (-0.1, -3, "right"),
           "Polymer EOR, full field": (0.1, -2, "left"), "Power from shore": (0.1, -2, "left")}
for o in opps:
    dx, dy, ha = offsets.get(o["name"], (0.1, 3, "left"))
    ax.text(o["doability"] + dx, o["d_npv"] + dy, o["name"], ha=ha, fontsize=11, color=INK)
ax.text(5.15, -12, "Quick wins: small but cheap and easy", color=INK2, fontsize=11, ha="right")
ax.axhline(0, color=INK2, lw=1)
ax.axvline(3, color=GRID, lw=1.5, ls="--"); ax.axhline(25, color=GRID, lw=1.5, ls="--")
ax.text(5.15, 70, "Do now", color=BLUE, fontsize=13, fontweight="bold", ha="right")
ax.text(0.9, 70, "Mature or reshape", color=INK2, fontsize=12)
ax.text(0.9, -60, "Drop (value-negative at $70)", color=ORANGE, fontsize=12)
ax.set_xlim(0.8, 5.2); ax.set_ylim(-65, 75)
ax.set_xlabel("Doability (1 = very hard, 5 = easy)"); ax.set_ylabel("\u0394 NPV10, $M")
save(fig, "07_opportunity_hopper.png")
results["opportunities"] = [{k: (round(v, 1) if isinstance(v, float) and np.isfinite(v) else v) for k, v in o.items()} for o in opps]

results["headline"] = {"npv10": round(r.npv), "npv0": round(r.npv0), "irr": round(r.irr * 100, 1), "pvpi": round(r.pvpi, 2),
                       "payback_year": r.payback_year, "max_exposure": round(r.max_exposure),
                       "recovered_mmbbl": round(r.prod_mmbbl.sum(), 1), "cop_year": int(r.cop_year),
                       "pv_capex": round(r.pv_capex)}
(OUT / "results.json").write_text(json.dumps(results, indent=2, default=str))
print(json.dumps(results["headline"], indent=1))
