"""Step 2: monthly cash flows, indicators and coverage of the instalments (bricks 6, 7 and 9 of the method).

One case = one productive use over the horizon. Energy and bill of each month computed once at creation;
for another future tariff, only a new price for the energy after the schedule, hence quick repeated evaluations.
"""
import numpy as np
import pandas as pd

import config
import step1_inputs as inputs


class Case:
    """Monthly inputs of one productive use, ready for many evaluations with different values."""

    def __init__(self, code):
        self.code = code
        self.eq = inputs.equipment.loc[code]
        self.inputs = inputs.revenue_inputs(code)
        start = pd.Period(self.eq["installed"], "M")
        parts = np.array([inputs.month_energy(code, start + m) for m in range(1, config.HORIZON + 1)])
        self.energy, self.known_bill, self.future_energy = parts.T          # kWh, F CFA, kWh per month
        self.future_tariff = config.FUTURE_TARIFF
        self.leases = inputs.leases[inputs.leases["code"] == code]

    def base_values(self):
        """Values of the base case (section 4 of the method)."""
        return dict(energy=1.0, revenue=self.inputs["revenue_base"], margin=1 - self.inputs["share_purchases"],
                    maintenance=self.inputs["maintenance"], other=self.inputs["other"], price=1.0,
                    rate=config.DISCOUNT, growth=0.0, wage=0.0, lifetime=self.eq["lifetime_years"], extra_price=None)

    def flows(self, v):
        """Month 0, months 1 to N of the project (brick 7) and monthly margin, for a set of values v."""
        growth = (1 + v["growth"]) ** (np.arange(config.HORIZON) / 12)
        scale = v["energy"] * (growth if self.inputs["production"] else 1)
        energy = self.energy * scale
        bill = (self.known_bill + self.future_energy * self.future_tariff) * scale
        if self.inputs["production"]:
            revenue = v["revenue"] * energy                                  # revenue per kWh times energy
        else:
            revenue = v["revenue"] * growth * np.ones(config.HORIZON)        # mean monthly revenue
        margin = revenue - (bill + (1 - v["margin"]) * revenue + v["maintenance"] + v["other"] + v["wage"])
        price = v["extra_price"] or self.eq["price"] * v["price"]
        equipment = np.zeros(config.HORIZON)                                 # equipment flows G_m of brick 7
        life = int(round(12 * v["lifetime"]))
        for m in range(life, config.HORIZON, life):                         # purchase again at each wear-out
            equipment[m - 1] -= price
        used = config.HORIZON % life
        if used:
            equipment[-1] += price * (life - used) / life                   # value left at month N
        equipment[-1] += self.eq["working_capital"]                         # working capital given back
        month0 = -(price + self.eq["other_costs"] + self.eq["working_capital"])
        return month0, margin + equipment, margin

    def npv(self, v):
        """Net present value of the project (brick 9)."""
        f0, f, _ = self.flows(v)
        i = (1 + v["rate"]) ** (1 / 12) - 1
        return f0 + (f * (1 + i) ** -np.arange(1, config.HORIZON + 1)).sum()

    def indicators(self, v):
        """NPV, IRR per year, discounted payback (months), profitability index and mean margin (brick 9)."""
        f0, f, margin = self.flows(v)
        i = (1 + v["rate"]) ** (1 / 12) - 1
        disc = (1 + i) ** -np.arange(1, config.HORIZON + 1)
        cumulative = f0 + np.cumsum(f * disc)
        payback = int(np.argmax(cumulative >= 0)) + 1 if (cumulative >= 0).any() else None
        inflows = (np.clip(f, 0, None) * disc).sum()
        outflows = -f0 + (np.clip(-f, 0, None) * disc).sum()
        return dict(npv=cumulative[-1], irr=irr(f0, f), payback_months=payback, pi=inflows / outflows,
                    mean_margin=margin.mean())

    def coverage(self, v):
        """For each instalment: margin since the previous due date, instalment and their ratio (brick 7)."""
        _, _, margin = self.flows(v)
        rows, previous = [], 0
        for _, r in self.leases.sort_values("due").iterrows():
            m = (pd.Period(r["due"], "M") - pd.Period(self.eq["installed"], "M")).n   # month of the due date
            if not 1 <= m <= config.HORIZON:
                continue
            earned = margin[previous:m].sum()
            rows.append(dict(code=self.code, number=r["number"], due=r["due"].date(), instalment=r["amount"],
                             margin=round(earned), coverage=round(earned / r["amount"], 2),
                             missing=round(max(0.0, r["amount"] - earned)), paid=r["paid"]))
            previous = m
        return pd.DataFrame(rows)


def irr(f0, f):
    """Internal rate of return per year; None without a single rate setting the NPV to zero (brick 9)."""
    def npv_at(i):
        return f0 + (f * (1 + i) ** -np.arange(1, len(f) + 1)).sum()
    low, middle, high = config.IRR_GRID
    grid = np.concatenate([np.linspace(low, middle, 101), np.linspace(middle, high, 96)[1:]])
    signs = np.sign([npv_at(i) for i in grid])
    changes = np.where(signs[:-1] != signs[1:])[0]
    if len(changes) != 1:
        return None
    lo, hi = grid[changes[0]], grid[changes[0] + 1]
    for _ in range(60):                                                     # halving of the interval
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if np.sign(npv_at(mid)) == np.sign(npv_at(lo)) else (lo, mid)
    return (1 + (lo + hi) / 2) ** 12 - 1
