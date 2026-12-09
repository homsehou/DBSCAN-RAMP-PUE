"""Step 3: sensitivity, Monte Carlo and thresholds (bricks 10 and 11 of the method)."""
import copy

import numpy as np
import pandas as pd

import config


def sensitivity(case):
    """NPV with one value at a time at its low and at its high value (brick 10).

    Low and high values: SENSITIVITY_FACTORS times the base value for revenue, margin, maintenance and other
    costs, the factors themselves for energy; PRICE_FACTOR, RATE_RANGE, GROWTH_HIGH and MINIMUM_WAGE for the
    others. For a negative margin (0241SAM), a lower NPV with the high factor."""
    base = case.base_values()
    lo, hi = config.SENSITIVITY_FACTORS
    tests = [("energy", lo, hi), ("revenue", lo * base["revenue"], hi * base["revenue"]),
             ("margin", lo * base["margin"], min(1.0, hi * base["margin"])),
             ("maintenance", lo * base["maintenance"], hi * base["maintenance"]),
             ("other", lo * base["other"], hi * base["other"]), ("price", 1.0, config.PRICE_FACTOR),
             ("rate", *config.RATE_RANGE), ("growth", 0.0, config.GROWTH_HIGH), ("wage", 0.0, config.MINIMUM_WAGE)]
    rows = [dict(code=case.code, value=name, npv_low=round(case.npv(dict(base, **{name: low}))),
                 npv_high=round(case.npv(dict(base, **{name: high})))) for name, low, high in tests]
    if case.code in config.EXTRA_PRICES:                                    # other price of the masterfile
        extra = config.EXTRA_PRICES[case.code]
        rows.append(dict(code=case.code, value=f"price {extra:.0f}", npv_low=None,
                         npv_high=round(case.npv(dict(base, extra_price=extra)))))
    return pd.DataFrame(rows)


def triangle(rng, centre, half, size):
    """Symmetric triangular draws around the base value; constant value for a zero half width (brick 10)."""
    if half <= 0:
        return np.full(size, float(centre))
    return rng.triangular(centre - half, centre, centre + half, size)


def monte_carlo(case, draws=config.DRAWS):
    """Share of the draws with a positive NPV, mean NPV and NPV of the 5 % worst draws (brick 10).

    Half width of the revenue and margin ranges: largest gap between a month and the base value, capped for
    positive revenue draws and margin draws between 0 and 1 (zero half width for a negative base margin);
    symmetric draws, hence a mean equal to the base value."""
    rng = np.random.default_rng(config.SEED)
    base = case.base_values()
    r_half = min((case.inputs["revenue_monthly"] - base["revenue"]).abs().max(), base["revenue"])
    m_half = min((case.inputs["margin_monthly"] - base["margin"]).abs().max(),
                 max(base["margin"], 0.0), 1 - base["margin"])
    h = config.HALF_WIDTH
    samples = dict(energy=triangle(rng, 1.0, h, draws), revenue=triangle(rng, base["revenue"], r_half, draws),
                   margin=triangle(rng, base["margin"], m_half, draws),
                   maintenance=triangle(rng, base["maintenance"], h * base["maintenance"], draws),
                   other=triangle(rng, base["other"], h * base["other"], draws))
    npv = np.array([case.npv(dict(base, **{k: s[n] for k, s in samples.items()})) for n in range(draws)])
    return dict(code=case.code, share_positive=(npv > 0).mean(), mean_npv=npv.mean(),
                npv_5pct_worst=np.percentile(npv, 5))


def with_tariff(case, tariff):
    """Copy of a case with another tariff for the months after the schedule."""
    other = copy.copy(case)
    other.future_tariff = tariff
    return other


def threshold(npv_of, low, high):
    """Value between low and high with a change of sign of the NPV, by halving of the interval; None without any."""
    if np.sign(npv_of(low)) == np.sign(npv_of(high)):
        return None
    for _ in range(50):
        mid = (low + high) / 2
        low, high = (mid, high) if np.sign(npv_of(mid)) == np.sign(npv_of(low)) else (low, mid)
    return (low + high) / 2


def thresholds(case):
    """Break-even tariff of the future months, minimum revenue and energy threshold (brick 11).

    Energy threshold: minimum for the mills and the tailoring, maximum for the cold and the incubator."""
    base = case.base_values()
    return dict(code=case.code,
                tariff_break_even=threshold(lambda t: with_tariff(case, t).npv(base), *config.TARIFF_SEARCH),
                revenue_min=threshold(lambda x: case.npv(dict(base, revenue=x)), 0.0,
                                      config.REVENUE_SEARCH * base["revenue"]),
                energy_threshold=threshold(lambda x: case.npv(dict(base, energy=x)), *config.ENERGY_SEARCH))
