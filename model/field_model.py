"""
Illustrative offshore oil field valuation model.

An annual, real-terms (constant dollars) cash flow model used to demonstrate
asset-management value analysis: point-forward NPV, capital efficiency,
5% sensitivities, the "Toucan" plot and an opportunity hopper.

All inputs are ILLUSTRATIVE. They are sized to look like a mid-size
offshore development, not to describe any real field.
"""
from __future__ import annotations

from dataclasses import dataclass, replace, field
import numpy as np

YEARS = 40  # model horizon from sanction (year 0)


@dataclass(frozen=True)
class FieldInputs:
    # Subsurface
    reserves_mmbbl: float = 160.0          # ultimate recoverable (P50)
    peak_rate_kbd: float = 40.0            # facility capacity, thousand bbl/day
    plateau_fraction: float = 0.45         # share of reserves produced before decline
    production_efficiency: float = 0.90    # uptime: actual / potential
    first_oil_year: int = 4                # years after sanction
    # Prices & costs (real 2026 USD)
    oil_price: float = 70.0                # $/bbl, flat real
    capex_musd: float = 2000.0             # development capex
    capex_phasing: tuple = (0.15, 0.30, 0.35, 0.20)
    opex_fixed_musd: float = 140.0         # $M per producing year
    opex_var_usd_bbl: float = 9.0          # $/bbl
    abex_musd: float = 450.0               # decommissioning, over 2 years
    # Fiscal
    tax_rate: float = 0.40                 # ring-fenced profit tax, capex expensed, losses carried forward
    discount_rate: float = 0.10
    # Extra incremental projects: list of (year, capex $M, extra opex $M/yr from that year)
    extra_capex: tuple = ()
    # Extra incremental volumes: list of (start year, MMbbl, number of years)
    extra_volumes: tuple = ()


@dataclass
class Result:
    years: np.ndarray
    prod_mmbbl: np.ndarray
    revenue: np.ndarray
    capex: np.ndarray
    opex: np.ndarray
    abex: np.ndarray
    tax: np.ndarray
    fcf: np.ndarray
    cop_year: int
    npv: float
    npv0: float
    irr: float
    pv_capex: float
    pvpi: float
    payback_year: float
    max_exposure: float
    extra: dict = field(default_factory=dict)


def production_profile(p: FieldInputs) -> np.ndarray:
    """Annual production (MMbbl). Plateau at capacity x efficiency, then
    exponential decline (rate proportional to remaining reserves).
    Lower efficiency defers volume rather than losing it."""
    qmax = p.peak_rate_kbd * 365 / 1000            # MMbbl/yr at 100% uptime
    d = qmax / (p.reserves_mmbbl * (1 - p.plateau_fraction))  # decline constant
    prod = np.zeros(YEARS)
    cum = 0.0
    for t in range(p.first_oil_year, YEARS):
        ramp = 0.5 if t == p.first_oil_year else 1.0
        potential = qmax * p.production_efficiency * ramp
        remaining = p.reserves_mmbbl - cum
        if cum < p.plateau_fraction * p.reserves_mmbbl:
            q = min(potential, remaining)
        else:
            q = min(potential, d * remaining * p.production_efficiency)
        prod[t] = max(q, 0.0)
        cum += prod[t]
    # incremental volumes from opportunities (start year, MMbbl, years), declining profile
    for (start, vol, n) in p.extra_volumes:
        w = np.arange(n, 0, -1, dtype=float)
        prod[start:start + n] += vol * w / w.sum()
    return prod


def run(p: FieldInputs, prod_override: np.ndarray | None = None) -> Result:
    yrs = np.arange(YEARS)
    prod = production_profile(p) if prod_override is None else prod_override.copy()

    capex = np.zeros(YEARS)
    for i, share in enumerate(p.capex_phasing):
        capex[i] += p.capex_musd * share
    extra_opex = np.zeros(YEARS)
    for (yr, c, o) in p.extra_capex:
        capex[yr] += c
        extra_opex[yr + 1:] += o

    revenue = prod * p.oil_price
    opex = np.where(prod > 0, p.opex_fixed_musd + prod * p.opex_var_usd_bbl, 0.0) + np.where(prod > 0, extra_opex, 0.0)

    # Economic cessation of production: last year with positive operating cash flow
    op_cf = revenue - opex
    producing = np.where((prod > 0) & (op_cf > 0))[0]
    cop = int(producing.max()) if len(producing) else p.first_oil_year
    prod[cop + 1:] = 0
    revenue[cop + 1:] = 0
    opex[cop + 1:] = 0

    abex = np.zeros(YEARS)
    if cop + 2 < YEARS:
        abex[cop + 1] = abex[cop + 2] = p.abex_musd / 2

    # Tax: ring-fenced, capex & abex deductible when spent, losses carried forward
    tax = np.zeros(YEARS)
    loss_cf = 0.0
    for t in yrs:
        profit = revenue[t] - opex[t] - capex[t] - abex[t] - loss_cf
        if profit > 0:
            tax[t] = profit * p.tax_rate
            loss_cf = 0.0
        else:
            loss_cf = -profit
    # late-life tax relief on abandonment losses (carry-back simplification)
    if loss_cf > 0:
        tax[cop + 2 if cop + 2 < YEARS else -1] -= loss_cf * p.tax_rate

    fcf = revenue - capex - opex - abex - tax
    df = (1 + p.discount_rate) ** -(yrs + 0.5)       # mid-year discounting from sanction
    npv = float((fcf * df).sum())
    pv_capex = float((capex * df).sum())
    cum = np.cumsum(fcf)
    pay = np.where(cum > 0)[0]
    return Result(
        years=yrs, prod_mmbbl=prod, revenue=revenue, capex=capex, opex=opex,
        abex=abex, tax=tax, fcf=fcf, cop_year=cop, npv=npv, npv0=float(fcf.sum()),
        irr=irr(fcf), pv_capex=pv_capex, pvpi=npv / pv_capex if pv_capex else np.nan,
        payback_year=float(pay[0]) if len(pay) else np.nan,
        max_exposure=float(-cum.min()),
    )


def irr(cf: np.ndarray) -> float:
    lo, hi = 0.0, 1.0
    f = lambda r: (cf * (1 + r) ** -np.arange(len(cf))).sum()
    if f(lo) * f(hi) > 0:
        return np.nan
    for _ in range(200):
        mid = (lo + hi) / 2
        if f(lo) * f(mid) <= 0:
            hi = mid
        else:
            lo = mid
    return mid


def point_forward_npv(r: Result, p: FieldInputs, from_year: int) -> float:
    """NPV at `from_year` of cash flows from that year on (sunk costs ignored)."""
    t = r.years[from_year:]
    df = (1 + p.discount_rate) ** -(t - from_year + 0.5)
    return float((r.fcf[from_year:] * df).sum())


def toucan(r: Result, p: FieldInputs):
    """Point-forward NPV per barrel of remaining reserves, by year."""
    remaining = r.prod_mmbbl[::-1].cumsum()[::-1]
    out = []
    for t in r.years:
        if remaining[t] <= 0.5:
            break
        out.append((t, point_forward_npv(r, p, t) / remaining[t], remaining[t]))
    return out


# --------------------------------------------------------------------------
# Analyses
# --------------------------------------------------------------------------
BASE = FieldInputs()


def sensitivities(base: FieldInputs = BASE, step: float = 0.05):
    """Favourable 5% move in each lever, all else equal (as in the webinar)."""
    b = run(base).npv
    cases = {
        "Reserves +5%": replace(base, reserves_mmbbl=base.reserves_mmbbl * (1 + step)),
        "Plateau 5% longer": replace(base, plateau_fraction=base.plateau_fraction * (1 + step)),
        "Oil price +5%": replace(base, oil_price=base.oil_price * (1 + step)),
        "CAPEX \u22125%": replace(base, capex_musd=base.capex_musd * (1 - step)),
        "OPEX \u22125%": replace(base, opex_fixed_musd=base.opex_fixed_musd * (1 - step),
                                    opex_var_usd_bbl=base.opex_var_usd_bbl * (1 - step)),
        "ABEX \u22125%": replace(base, abex_musd=base.abex_musd * (1 - step)),
        "Production efficiency +5% (rel.)": replace(base, production_efficiency=min(0.99, base.production_efficiency * (1 + step))),
    }
    rows = []
    for name, p in cases.items():
        n = run(p).npv
        rows.append((name, n - b, (n - b) / b))
    rows.sort(key=lambda x: abs(x[1]), reverse=True)
    return b, rows


def schedule_slip(base: FieldInputs = BASE, years: int = 1, capex_overrun: float = 0.10):
    """'Schedule kills you': first oil 1 year late plus the cost overrun that usually comes with it."""
    late = replace(base, first_oil_year=base.first_oil_year + years,
                   capex_phasing=tuple(list(base.capex_phasing) + [0.0]),
                   capex_musd=base.capex_musd * (1 + capex_overrun))
    late_only = replace(base, first_oil_year=base.first_oil_year + years,
                        capex_phasing=tuple(list(base.capex_phasing) + [0.0]))
    return run(late_only).npv, run(late).npv


def efficiency_test(base: FieldInputs = BASE):
    """Webinar claim: going from 85% to 90% uptime adds surprisingly little NPV,
    because deferred barrels are produced later, not lost."""
    lo = replace(base, production_efficiency=0.85)
    hi = replace(base, production_efficiency=0.90)
    r_lo, r_hi = run(lo), run(hi)
    return r_lo, r_hi


OPPORTUNITIES = [
    # name, input changes, doability (1 = very hard, 5 = easy; analyst judgement), category
    ("Infill well", dict(extra_volumes=((8, 4.0, 4),), extra_capex=((7, 90.0, 0.0),)), 4.2, "Subsurface"),
    ("Topsides debottleneck (+10% capacity)", dict(peak_rate_kbd=44.0, extra_capex=((4, 120.0, 0.0),)), 3.4, "Facilities"),
    ("Uptime programme 90\u219293%", dict(production_efficiency=0.93, extra_capex=((5, 10.0, 5.0),)), 4.5, "Operations"),
    ("Vessel & logistics re-tender", dict(opex_fixed_musd=126.0, extra_capex=((5, 5.0, 0.0),)), 4.0, "Commercial"),
    ("Nearby discovery tie-back", dict(extra_volumes=((11, 15.0, 6),), extra_capex=((9, 380.0, 0.0), (10, 0.0, 12.0))), 2.6, "Subsurface"),
    ("Polymer EOR, full field", dict(extra_volumes=((14, 8.0, 6),), extra_capex=((12, 450.0, 15.0),)), 1.4, "Subsurface"),
    ("Campaign decommissioning (ABEX \u221215%)", dict(abex_musd=382.5), 3.6, "Decommissioning"),
    ("Late-life gas lift", dict(extra_volumes=((13, 3.0, 4),), extra_capex=((12, 60.0, 4.0),)), 3.8, "Subsurface"),
    ("Power from shore", dict(opex_fixed_musd=126.0, extra_capex=((6, 300.0, 0.0),)), 1.8, "Facilities"),
    ("Chemical & water-handling optimisation", dict(opex_var_usd_bbl=8.4, extra_capex=((5, 4.0, 0.0),)), 4.7, "Operations"),
]


def opportunity_hopper(base: FieldInputs = BASE):
    b = run(base)
    rows = []
    for name, changes, doability, cat in OPPORTUNITIES:
        r = run(replace(base, **changes))
        d_npv = r.npv - b.npv
        d_pvcapex = r.pv_capex - b.pv_capex
        rows.append(dict(name=name, category=cat, d_npv=d_npv, doability=doability,
                         d_pvcapex=d_pvcapex, pvpi=(d_npv / d_pvcapex) if d_pvcapex > 1 else np.inf))
    return rows


LIFECYCLE = [  # (label, start year, end year inclusive) filled at runtime
    "Pre-production", "Ramp-up", "Plateau", "Early decline", "Late decline", "Abandonment",
]


def lifecycle_phases(r: Result, p: FieldInputs):
    prod = r.prod_mmbbl
    qcap = p.peak_rate_kbd * 365 / 1000 * p.production_efficiency
    first = p.first_oil_year
    plateau_end = max(t for t in range(first + 1, r.cop_year + 1) if prod[t] >= 0.97 * qcap)
    # early decline until rate falls to 40% of plateau
    early_end = max(t for t in range(plateau_end + 1, r.cop_year + 1) if prod[t] >= 0.4 * qcap)
    return [
        ("Pre-production", 0, first - 1),
        ("Ramp-up", first, first),
        ("Plateau", first + 1, plateau_end),
        ("Early decline", plateau_end + 1, early_end),
        ("Late decline", early_end + 1, r.cop_year),
        ("Abandonment", r.cop_year + 1, r.cop_year + 2),
    ]


if __name__ == "__main__":
    r = run(BASE)
    print(f"NPV10 ${r.npv:,.0f}M | NPV0 ${r.npv0:,.0f}M | IRR {r.irr:.1%} | PVPI {r.pvpi:.2f} | "
          f"payback yr {r.payback_year:.0f} | COP yr {r.cop_year} | recovered {r.prod_mmbbl.sum():.1f} MMbbl")
