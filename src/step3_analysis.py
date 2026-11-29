"""Step 3: analyses of the monthly results, without any new calibration.

Table of the models (3.1), monthly indicators measured (3.3), comparison of the seasons that follow each
other (3.4) and same month of two years (3.5).
Run: python src/step3_analysis.py"""
import config                                      # settings of the method (first, before numpy)
import json                                        # reading of the result files
import zlib                                        # number computed from a text, for the seed of a draw
import numpy as np                                 # numerical arrays and calculations
import pandas as pd                                # tables of data (DataFrame)
import common                                      # tools shared by the steps
from step1_data import circular_draws, draw_means  # circular block bootstrap of step 1.3

ELIGIBLE = ("to calibrate", f"fewer than {config.MIN_RUNNING_DAYS} running days")   # periods analysed


def rng_of(text):
    """Random generator with a seed made of the noise seed and a number computed from a text."""
    return np.random.default_rng([config.NOISE_SEED, zlib.crc32(text.encode())])


# ---------------------------------------------------------------------------------------------
# 3.1 Table of the models
# ---------------------------------------------------------------------------------------------
def model_table():
    """One row per model: period, season, days, RAMP settings, six criteria with each seed, sampling error,
    thresholds of the note J and realism; written as results/calibration/models.csv."""
    rows = []                                                            # one row per result file
    for path in sorted(config.CALIBRATION.glob("*.json")):
        p = json.loads(path.read_text())                                 # result file of step 2.5
        row = {k: p[k] for k in ("name", "client", "family", "period", "fleet", "season", "season_year",
                                 "retained_days", "running_days", "nameplate_W", "func_time", "func_cycle",
                                 "occasional_use", "random_var_w", "continuous", "cycle_period")}   # identity and settings
        row["windows"] = " ".join(f"{a}-{b}" for a, b in p["windows"])   # windows in minutes
        row["duty_cycles"] = " ".join(f"{c['duty_cycle']:.3f}" for c in p["cycles"])   # duty cycle of each cycle
        for k in config.CRITERIA:
            row[f"{k}_seed_1"], row[f"{k}_seed_2"] = p["criteria_seed_1"][k], p["criteria_seed_2"][k]
            row[f"{k}_chance"] = p["chance"][k]                          # sampling error
        for k in config.CRITERIA:                                        # thresholds of the note J
            row[f"{k}_threshold"] = p["thresholds"][k]
        row.update(p["realism"])                                         # two measures of realism
        row["replica_gap_W"] = p["replica_gap_W"]                        # gap of the replica to RAMP (0 if same days)
        rows.append(row)                                                 # row of this model
    t = pd.DataFrame(rows)                                               # table of the models
    t.to_csv(config.CALIBRATION / "models.csv", index=False)             # writing of the table
    print("models:", len(t), "| largest gap of the replica:", t.replica_gap_W.max(), "W")
    return t


# ---------------------------------------------------------------------------------------------
# 3.3 Monthly indicators measured
# ---------------------------------------------------------------------------------------------
def monthly_indicators(targets):
    """Sub-step 3.3: energy per day and its 90 % interval, peak of the mean profile and its hour, load
    factor and share of running days of every period analysed (periods out of service and fleets of
    unknown nameplate left out)."""
    rows = []                                                            # one row per period
    for name, r in targets[targets.status.isin(ELIGIBLE)].iterrows():
        X, running = common.retained_days(config.TARGETS, r)             # retained days and running flags
        e = X.sum(axis=1) * 0.25 / 1000                                  # energy of each day (kWh)
        draws = e[circular_draws(len(e), rng_of(name), config.BOOTSTRAP_DRAWS)].mean(axis=1)   # bootstrap means
        y = X.mean(axis=0)                                               # mean profile of the period
        rows.append({"name": name, "client": r.client, "family": r.family, "period": r.period,
                     "season": r.season, "season_year": r.season_year, "status": r.status,
                     "retained_days": len(X), "running_days": int(running.sum()), "kWh_day": e.mean(),
                     "kWh_day_low": np.percentile(draws, config.INTERVAL_PERCENTILES[0]),
                     "kWh_day_high": np.percentile(draws, config.INTERVAL_PERCENTILES[1]),
                     "peak_W": y.max(), "peak_hour": y.argmax() / 4, "load_factor": y.mean() / max(y.max(), 1e-9),
                     "running_share": float(running.mean())})            # indicators of the period
    t = pd.DataFrame(rows)                                               # table of the periods
    t.to_csv(config.ANALYSIS / "monthly.csv", index=False)               # writing of the table
    print("monthly indicators:", len(t), "periods")


# ---------------------------------------------------------------------------------------------
# 3.4 Comparison of the seasons that follow each other
# ---------------------------------------------------------------------------------------------
def season_days(targets):
    """Retained days of each client, season and year (periods analysed only), with their energies."""
    groups = {}                                                          # (client, season, year) -> days
    for _, r in targets[targets.status.isin(ELIGIBLE) & (targets.season != config.OUTSIDE_SEASONS)].iterrows():
        X, _ = common.retained_days(config.TARGETS, r)                   # retained days of the period
        key = (r.client, r.site, r.season, int(r.season_year))           # season-year of the period
        groups.setdefault(key, []).append((r.first_day, r.last_day, X))  # days of the period, with its dates
    return {k: (min(v[0] for v in g), max(v[1] for v in g), np.vstack([v[2] for v in g])) for k, g in groups.items()}


def permutation_p(XA, XB, statistic, rng):
    """Probability, under the exchange of the days between the two seasons, of a statistic at least as
    large as the observed one (with the observed value counted once)."""
    pooled, nA = np.vstack([XA, XB]), len(XA)                            # days of both seasons, size of A
    observed = statistic(XA, XB)
    count = 0                                                            # permutations at least as large
    for start in range(0, config.PERMUTATIONS, 1000):                    # permutations by chunks of 1 000
        size = min(1000, config.PERMUTATIONS - start)                    # permutations in this chunk
        order = np.argsort(rng.random((size, len(pooled))), axis=1)      # random order of the days
        M = np.zeros((size, len(pooled)))                                # membership of season A
        np.put_along_axis(M, order[:, :nA], 1.0, axis=1)                 # first nA days of each order in A
        A = M @ pooled / nA                                              # mean day of A in each permutation
        B = (1 - M) @ pooled / (len(pooled) - nA)                        # mean day of B in each permutation
        count += int((statistic(A, B, means=True) >= observed - 1e-12).sum())   # permutations at least as large
    return (1 + count) / (1 + config.PERMUTATIONS)                       # probability of the test


def energy_gap(A, B, means=False):
    """Absolute gap of the daily energy (kWh) between two groups of days, or between mean days."""
    a = A.sum(axis=-1) * 0.25 / 1000 if means else A.sum(axis=1).mean() * 0.25 / 1000   # energy of A
    b = B.sum(axis=-1) * 0.25 / 1000 if means else B.sum(axis=1).mean() * 0.25 / 1000   # energy of B
    return np.abs(b - a)


def hours_gap(A, B, means=False):
    """Share of the energy placed at other hours: half the sum of the absolute gaps between the two mean
    days, each divided by its own energy."""
    a = A if means else A.mean(axis=0)                                   # mean day of A
    b = B if means else B.mean(axis=0)                                   # mean day of B
    pa = a / np.maximum(a.sum(axis=-1, keepdims=True), 1e-9)             # normalised mean day of A
    pb = b / np.maximum(b.sum(axis=-1, keepdims=True), 1e-9)             # normalised mean day of B
    return 0.5 * np.abs(pa - pb).sum(axis=-1)                            # share of the energy placed elsewhere


def season_comparisons(targets):
    """Sub-step 3.4: energy per day and hours of use of two seasons that follow each other (same client),
    with a permutation test at the level FAMILY_RISK / k, k comparisons without a tariff change between them."""
    groups = season_days(targets)                                        # retained days per season-year
    keep = {k: v for k, v in groups.items() if len(v[2]) >= config.MIN_SEASON_DAYS}   # season-years with enough days
    rows = []                                                            # one row per comparison
    for client in sorted({k[0] for k in keep}):                          # each client in turn
        ranked = sorted((common.season_rank(k[1], k[2], k[3]), k) for k in keep if k[0] == client)
        for (ra, a), (rb, b) in zip(ranked, ranked[1:]):                 # each season-year and the next one
            if rb != ra + 1:                                             # a season is missing between them
                continue                                                 # not compared
            (fa, la, XA), (fb, lb, XB) = keep[a], keep[b]                # days of both seasons
            rows.append({"client": client, "season_a": f"{a[2]} {a[3]}", "season_b": f"{b[2]} {b[3]}",
                         "days_a": len(XA), "days_b": len(XB), "XA": XA, "XB": XB,
                         "tariff": any(fa <= x <= lb for x in config.TARIFF_CHANGES)})   # tariff drop inside
    k = sum(not r["tariff"] for r in rows)                               # number k of comparisons interpreted
    level = config.FAMILY_RISK / max(k, 1)                               # level of each test
    out = []                                                             # rows of the output table
    for r in rows:
        XA, XB = r.pop("XA"), r.pop("XB")                                # days of both seasons
        rng = rng_of(r["client"] + r["season_a"] + r["season_b"])        # generator of this comparison
        ea, eb = XA.sum(axis=1) * 0.25 / 1000, XB.sum(axis=1) * 0.25 / 1000   # daily energies (kWh)
        da = ea[circular_draws(len(ea), rng, config.BOOTSTRAP_DRAWS)].mean(axis=1)   # bootstrap means of A
        db = eb[circular_draws(len(eb), rng, config.BOOTSTRAP_DRAWS)].mean(axis=1)   # bootstrap means of B
        p_energy = permutation_p(XA, XB, energy_gap, rng)                # test of the energy per day
        p_hours = permutation_p(XA, XB, hours_gap, rng)                  # test of the hours of use
        out.append({**r, "kWh_day_a": ea.mean(), "kWh_day_b": eb.mean(), "gap_kWh_day": eb.mean() - ea.mean(),
                    "gap_pct": 100 * (eb.mean() / max(ea.mean(), 1e-9) - 1),
                    "gap_low": np.percentile(db - da, config.INTERVAL_PERCENTILES[0]),
                    "gap_high": np.percentile(db - da, config.INTERVAL_PERCENTILES[1]),
                    "p_energy": p_energy, "energy_established": (not r["tariff"]) and p_energy <= level,
                    "hours_moved": float(hours_gap(XA, XB)), "p_hours": p_hours,
                    "hours_established": (not r["tariff"]) and p_hours <= level, "level": level})
    t = pd.DataFrame(out)                                                # table of the comparisons
    t.to_csv(config.ANALYSIS / "season_comparisons.csv", index=False)    # writing of the table
    print(f"season comparisons: {len(t)} | interpreted: {k} | level {level:.4f} | energy established:",
          int(t.energy_established.sum()) if len(t) else 0, "| hours established:", int(t.hours_established.sum()) if len(t) else 0)
    profiles = []                                                        # normalised mean day of each season-year
    for key, (_, _, X) in keep.items():
        P = draw_means(X, circular_draws(len(X), rng_of("".join(map(str, key))), config.BOOTSTRAP_DRAWS))
        P = P / np.maximum(P.sum(axis=1, keepdims=True), 1e-9)           # each draw divided by its energy
        y = X.mean(axis=0) / max(X.mean(axis=0).sum(), 1e-9)             # normalised mean day
        low, high = np.percentile(P, config.INTERVAL_PERCENTILES, axis=0)   # 90 % band
        for s in range(config.SLOTS_PER_DAY):
            profiles.append({"client": key[0], "season": key[2], "season_year": key[3], "slot": s,
                             "share": y[s], "low": low[s], "high": high[s], "days": len(X)})
    pd.DataFrame(profiles).to_csv(config.ANALYSIS / "season_profiles.csv", index=False)   # writing of the table


# ---------------------------------------------------------------------------------------------
# 3.5 Same month of two years
# ---------------------------------------------------------------------------------------------
def year_pairs():
    """Sub-step 3.5: change of the energy per day between the same month of two consecutive years."""
    mon = pd.read_csv(config.ANALYSIS / "monthly.csv")                   # monthly indicators
    mon = mon[mon.status == "to calibrate"].copy()                       # calibrated periods only
    mon["same"] = mon.period.str[5:]                                     # month, or half-month, of the year
    mon["year"] = mon.period.str[:4].astype(int)                         # year of the period
    pairs = []                                                           # same month of two consecutive years
    for (client, same), g in mon.groupby(["client", "same"]):            # each client and month of the year
        g = g.sort_values("year").to_dict("records")                     # periods in time order
        for a, b in zip(g, g[1:]):                                       # each period and the next one
            if b["year"] == a["year"] + 1:                               # consecutive years
                pairs.append({"client": client, "month": same, "first": a["period"], "second": b["period"],
                              "kWh_day_first": a["kWh_day"], "kWh_day_second": b["kWh_day"],
                              "change_pct": 100 * (b["kWh_day"] / max(a["kWh_day"], 1e-9) - 1)})
    pd.DataFrame(pairs).to_csv(config.ANALYSIS / "year_pairs.csv", index=False)   # writing of the table
    print("year pairs:", len(pairs))


if __name__ == "__main__":
    config.ANALYSIS.mkdir(parents=True, exist_ok=True)                   # folder of this step
    targets = common.target_table()                                      # targets of step 1
    model_table()                                                        # 3.1 table of the models
    if config.TARGET_UNIT == "month":                                    # 3.3 to 3.5 built on the monthly targets
        monthly_indicators(targets)                                      # 3.3 monthly indicators
        season_comparisons(targets)                                      # 3.4 comparison of the seasons
        year_pairs()                                                     # 3.5 same month of two years
