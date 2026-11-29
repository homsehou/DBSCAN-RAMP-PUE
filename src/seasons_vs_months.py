"""Comparison of the seasonal study with the monthly study, without any new calibration.

A seasonal target holds every retained day of an appliance in one season of one year; its months are the
monthly targets of the same appliance, fleet, season and year that have a monthly model. For each seasonal
model: its six criteria next to the mean, median and maximum of those of its monthly models (1); the
seasonal model compared with the target of each of its months, next to the model of that month (2); the
sampling error of the season next to that of its months (3).
One figure per season-year: each month with its target, its monthly model and the seasonal model.
Run, after the seasonal chain (TARGET_UNIT=season python src/run.py --to 4): python src/seasons_vs_months.py"""
import config                                      # settings of the method (first, before numpy)
import numpy as np                                 # numerical arrays and calculations
import pandas as pd                                # tables of data (DataFrame)
import matplotlib                                  # figures written to files
matplotlib.use("Agg")                              # figures written to files, without a screen
import matplotlib.pyplot as plt                    # drawing functions of matplotlib
import common                                      # tools shared by the steps
from step4_figures import LABELS, SIGNED, shown, steps, worst_values   # display of the criteria

MONTHS, SEASONS = config.RESULTS_OF["month"], config.RESULTS_OF["season"]   # results of the two studies
OUT = SEASONS / "comparison"                       # tables of the comparison
PLATES = SEASONS / "figures" / "comparison"        # one figure per season-year
KEYS = config.CRITERIA                             # the six criteria of the shape


# ---------------------------------------------------------------------------------------------
# Models of the two studies
# ---------------------------------------------------------------------------------------------
def models(results):
    """Table of the models of one study (step 3.1), with an empty text for a single fleet."""
    m = pd.read_csv(results / "calibration" / "models.csv").fillna({"fleet": ""})   # table of the models
    return m.sort_values(["client", "period"]).reset_index(drop=True)   # appliances, then periods in time order


def months_of(s, monthly):
    """Monthly models of the same appliance, fleet, season and year as the seasonal model s, in time order."""
    same = ((monthly.client == s.client) & (monthly.fleet == s.fleet) & (monthly.season == s.season)
            & (monthly.season_year == s.season_year))                    # months of the season-year
    return monthly[same].sort_values("period")


def profiles(name):
    """Mean day simulated by the RAMP model of a seasonal target, with each of the two check seeds."""
    c = SEASONS / "calibration"                                          # result folder of the seasonal models
    return np.load(c / f"{name}_profile.npy"), np.load(c / f"{name}_profile_seed2.npy")


def month_target(name):
    """Measured mean day of a monthly target (step 1.3)."""
    return np.load(MONTHS / "targets" / "noise" / f"{name}.npz")["target"]


def worst(a, b):
    """Value of each criterion with the seed that is the farthest from zero."""
    return {k: a[k] if abs(a[k]) >= abs(b[k]) else b[k] for k in KEYS}


# ---------------------------------------------------------------------------------------------
# Tables of the comparison
# ---------------------------------------------------------------------------------------------
def season_on_months(seasonal, monthly):
    """One row per seasonal model and month: the monthly model and the seasonal model compared with the
    target of that month (six criteria with the worst seed)."""
    rows = []                                                            # one row per season and month
    for _, s in seasonal.iterrows():
        p1, p2 = profiles(s["name"])                                     # mean days of the seasonal model
        for _, m in months_of(s, monthly).iterrows():                    # each of its months
            y = month_target(m["name"])                                  # target of the month
            c1, c2 = common.criteria(y, p1), common.criteria(y, p2)      # seasonal model, each seed
            w = worst(c1, c2)                                            # worst seed of each criterion
            row = {"season_name": s["name"], "month_name": m["name"], "client": s.client, "family": s.family,
                   "month": m.period, "month_days": m.retained_days}
            for k in KEYS:                                               # both models, each criterion
                row[f"{k}_month_model"] = worst_values(pd.DataFrame([m]), k).iloc[0]   # model of the month
                row[f"{k}_season_model"] = w[k]                          # seasonal model on the month
                row[f"{k}_month_chance"] = m[f"{k}_chance"]              # sampling error of the month
            rows.append(row)                                             # row of this month
    return pd.DataFrame(rows)


def season_vs_months(seasonal, monthly, on_months):
    """One row per seasonal model: dates and days of the season; its months; each criterion of the season next
    to the mean, median and maximum of the absolute values of its monthly models; sampling error of the season
    and median of its months."""
    targets = common.target_table(SEASONS / "targets")                   # seasonal targets of step 1
    rows = []                                                            # one row per seasonal model
    for _, s in seasonal.iterrows():
        m = months_of(s, monthly)                                        # monthly models of the same season-year
        row = {"name": s["name"], "client": s.client, "family": s.family, "fleet": s.fleet, "season": s.season,
               "season_year": s.season_year, "period": s.period, "first_day": targets.loc[s["name"], "first_day"],
               "last_day": targets.loc[s["name"], "last_day"], "retained_days": s.retained_days,
               "months": len(m), "month_days_mean": m.retained_days.mean()}
        for k in KEYS:
            v = worst_values(m, k).abs()                                 # monthly models, worst seed
            row[f"{k}_season"] = worst_values(pd.DataFrame([s]), k).iloc[0]   # seasonal model, worst seed
            row.update({f"{k}_months_mean": v.mean(), f"{k}_months_median": v.median(), f"{k}_months_max": v.max()})
            row[f"{k}_chance_season"] = s[f"{k}_chance"]                 # sampling error of the season
            row[f"{k}_chance_months_median"] = m[f"{k}_chance"].median()   # median sampling error of its months
        rows.append(row)                                                 # row of this seasonal model
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------------------------
# One figure per season-year
# ---------------------------------------------------------------------------------------------
def model_text(nrmse, energy):
    """NRMSE and energy gap of a model, for a panel title."""
    return f"NRMSE {100 * nrmse:.1f} %, energy {energy:+.1f} %"


def comparison_figure(s, monthly, on_months):
    """Each month of a season-year (one panel): its target (area), its monthly model (blue dashes) and the
    seasonal model (orange dots, first seed), with the NRMSE and the energy gap of both models."""
    m = months_of(s, monthly)                                            # monthly models of the season
    o = on_months[on_months.season_name == s["name"]].set_index("month_name")   # seasonal model on each month
    p1, _ = profiles(s["name"])                                          # seasonal model, first seed
    cols = min(2, len(m))                                                # two panels per row, one for a single month
    rows = int(np.ceil(len(m) / cols))
    fig, axes = plt.subplots(rows, cols, figsize=(11, 2.9 * rows + 1.3), sharex=True, sharey=True,
                             layout="constrained", squeeze=False)        # panels with the same axes
    h = np.arange(97) / 4                                                # hours 0 to 24
    top = 0.0                                                            # highest value of the figure
    for ax, (_, r) in zip(axes.flat, m.iterrows()):                      # each month in turn
        y = month_target(r["name"])                                      # target of the month
        own = np.load(MONTHS / "calibration" / f"{r['name']}_profile.npy")   # monthly model, first seed
        ax.fill_between(h, 0, steps(y), step="post", color=config.AREA, lw=0)   # area of the target
        ax.step(h, steps(y), where="post", color=config.MEASURED, lw=1.4, label="target of the month")
        ax.step(h, steps(own), where="post", color=config.MODEL, lw=1.6, ls="--", label="model of the month")
        ax.step(h, steps(p1), where="post", color=config.SEASON_MODEL, lw=1.6, ls=":", label="model of the season")
        top = max(top, y.max(), own.max(), p1.max())                     # room for every curve
        k = o.loc[r["name"]]                                             # both models on this month
        ax.set_title(f"{r.period} ({r.retained_days} days)\n"
                     f"model of the month: {model_text(k.NRMSE_month_model, k.err_E_pct_month_model)}\n"
                     f"model of the season: {model_text(k.NRMSE_season_model, k.err_E_pct_season_model)}",
                     loc="left", fontsize=9)                             # title of the panel
    for ax in axes.flat[len(m):]:                                        # panels left over
        ax.set_visible(False)
    for i, ax in enumerate(axes.flat[:len(m)]):
        ax.set_xlim(0, 24)
        ax.set_ylim(0, 1.05 * top)                                       # same power axis everywhere
        ax.set_xticks(range(0, 25, 3))                                   # a tick every 3 hours
        if i + cols >= len(m):                                           # lowest panel of its column
            ax.tick_params(labelbottom=True)                             # hours shown under it
            ax.set_xlabel("hour of the day")                             # label of the horizontal axis
    for ax in axes[:, 0]:                                                # panels of the left column
        ax.set_ylabel("power (W)")                                       # label of the vertical axis
    fig.legend(*axes.flat[0].get_legend_handles_labels(), loc="outside lower center", ncol=3,
               frameon=False)                                            # legend under the panels
    nrmse, energy = (worst_values(pd.DataFrame([s]), k).iloc[0] for k in ("NRMSE", "err_E_pct"))   # NRMSE and energy gap of the seasonal model
    fig.suptitle(f"{s.client}, {config.FAMILY_NAMES[s.family]}, {s.period}{', ' + s.fleet if s.fleet else ''}: "
                 f"model of the season ({s.retained_days} days) on its season, {model_text(nrmse, energy)}",
                 fontsize=10.5, x=0.01, ha="left")                       # title of the figure
    fig.savefig(PLATES / f"{s['name']}.png")                             # writing of the figure
    plt.close(fig)                                                       # memory of the figure freed


# ---------------------------------------------------------------------------------------------
# Tables shown in the notebook of the seasonal study
# ---------------------------------------------------------------------------------------------
def table():
    """Table of the comparison, one row per seasonal model (written by this file)."""
    return pd.read_csv(OUT / "season_vs_months.csv").fillna({"fleet": ""})


def on_months_table():
    """Seasonal models judged on each of their months (written by this file)."""
    return pd.read_csv(OUT / "season_model_on_months.csv")


def summary():
    """Per family: seasonal models, months with a monthly model, and the median NRMSE and median absolute
    energy gap on those months of the model of the month and of the model of the season."""
    t, o = table(), on_months_table()                                    # the two tables of the comparison
    rows = []                                                            # one row per family, then all
    for fam in list(config.FAMILY_ORDER) + ["all"]:                      # each family, then all of them
        g = t if fam == "all" else t[t.family == fam]                    # seasonal models of the family
        h = o if fam == "all" else o[o.family == fam]                    # months of these seasonal models
        rows.append({"family": fam if fam == "all" else config.FAMILY_NAMES[fam],
                     "seasonal models": len(g), "months with a monthly model": len(h),
                     "median NRMSE (%), model of the month": round(100 * h.NRMSE_month_model.median(), 1),
                     "median NRMSE (%), model of the season": round(100 * h.NRMSE_season_model.median(), 1),
                     "median |energy| (%), model of the month": round(h.err_E_pct_month_model.abs().median(), 1),
                     "median |energy| (%), model of the season": round(h.err_E_pct_season_model.abs().median(), 1)})
    return pd.DataFrame(rows).set_index("family")


def sampling_error_summary():
    """Per family and criterion, median sampling error over the seasonal targets and over their months."""
    t, o = table(), on_months_table()                                    # the two tables of the comparison
    rows = []                                                            # one row per family and criterion
    for fam in config.FAMILY_ORDER:
        g, h = t[t.family == fam], o[o.family == fam]                    # its seasons and their months
        for k in KEYS:
            rows.append({"family": config.FAMILY_NAMES[fam], "criterion": LABELS[k],
                         "median sampling error, seasons": shown(k, g[f"{k}_chance_season"].median()),
                         "median sampling error, months": shown(k, h[f"{k}_month_chance"].median())})
    return pd.DataFrame(rows).set_index(["family", "criterion"])


def energy_spread():
    """Energy per day of the months of each season-year with at least two monthly models: lowest and highest
    over its months and their ratio, sorted by the ratio."""
    o = on_months_table()                                                # seasonal models on their months
    kwh = common.target_table(MONTHS / "targets").kWh_day                # energy per day of each monthly target
    o["kWh_day"] = o.month_name.map(kwh)                                 # energy per day of each month
    o = o.sort_values("kWh_day")                                         # months from the lowest energy
    g = o.groupby("season_name").agg(months=("month", "size"), lowest_month=("month", "first"),
                                     lowest=("kWh_day", "first"), highest_month=("month", "last"),
                                     highest=("kWh_day", "last"))
    g = g[g.months >= 2]                                                 # seasons with at least two months
    g["ratio"] = g.highest / g.lowest                                    # highest over lowest energy per day
    g = g.rename(columns={"lowest_month": "lowest month", "lowest": "lowest kWh/day", "highest_month": "highest month",
                          "highest": "highest kWh/day"})
    return g.sort_values("ratio").round(3)


def identity(client):
    """Seasonal models of an appliance: site, nameplate, first and last day, number of models."""
    t, info = table(), common.clients().loc[client]                      # comparison table and appliance
    g = t[t.client == client]                                            # seasonal models of the appliance
    m = models(SEASONS)                                                  # seasonal models, with their nameplate
    return pd.DataFrame([{"PUE": client, "family": config.FAMILY_NAMES[info.family], "site": info.site,
                          "nameplate (W)": m[m.client == client].nameplate_W.iloc[0], "first day": g.first_day.min(),
                          "last day": g.last_day.max(), "seasonal models": len(g)}]).set_index("PUE")


def season_table(name):
    """Six criteria of a seasonal model (worst seed) next to the mean, median and maximum of the absolute
    values of its monthly models, and the sampling error of the season next to the median of its months."""
    r = table().set_index("name").loc[name]                              # row of the seasonal model
    rows = []                                                            # one row per criterion
    for k in KEYS:
        months = [shown(k, r[f"{k}_months_{f}"]) if r.months else "" for f in ("mean", "median", "max")]
        rows.append({"criterion": LABELS[k], "season model": shown(k, r[f"{k}_season"], k in SIGNED), "months: mean of |model|": months[0],
                     "median": months[1], "max": months[2], "sampling error, season": shown(k, r[f"{k}_chance_season"]),
                     "sampling error, months (median)": shown(k, r[f"{k}_chance_months_median"]) if r.months else ""})
    return pd.DataFrame(rows).set_index("criterion")


def show_comparison(name):
    """Figure of the months of a seasonal model, in the notebook."""
    from IPython.display import Image, display                           # display in the notebook
    display(Image(filename=str(PLATES / f"{name}.png"), width=900))


if __name__ == "__main__":
    for folder in (OUT, PLATES):                                         # the two output folders
        folder.mkdir(parents=True, exist_ok=True)
    seasonal, monthly = models(SEASONS), models(MONTHS)                  # models of the two studies
    on_months = season_on_months(seasonal, monthly)                      # seasonal models on their months
    on_months.to_csv(OUT / "season_model_on_months.csv", index=False)    # writing of the table
    t = season_vs_months(seasonal, monthly, on_months)                   # one row per seasonal model
    t.to_csv(OUT / "season_vs_months.csv", index=False)                  # writing of the table
    for _, s in seasonal.iterrows():
        if len(months_of(s, monthly)):                                   # a figure when it has monthly models
            comparison_figure(s, monthly, on_months)
    print("seasonal models:", len(t), "| months compared:", len(on_months), "| figures:", len(list(PLATES.glob("*.png"))))
