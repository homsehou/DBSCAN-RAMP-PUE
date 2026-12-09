"""Step 4: figures of the results, without any new calculation.

One plate per model (4.1), energy per day of every month (figure S1, 4.2), normalised mean day of every
season (figure S2, 4.3) and range of each criterion over the models of each appliance (4.4).
Run: python src/step4_figures.py"""
import config                                      # settings of the method (first, before numpy)
import json                                        # reading of the result files
import numpy as np                                 # numerical arrays and calculations
import pandas as pd                                # tables of data (DataFrame)
import matplotlib                                  # figures written to files
matplotlib.use("Agg")                              # figures written to files, without a screen
import matplotlib.pyplot as plt                    # drawing functions of matplotlib
from matplotlib.lines import Line2D                # line samples of the legends
from matplotlib.patches import Patch               # coloured squares of the legends
import common                                      # tools shared by the steps

plt.rcParams.update(config.FIGURE_STYLE)           # style of the figures
NAMES = {"NRMSE": "NRMSE", "LDC_err": "LDC", "FFT_err": "FFT", "err_E_pct": "energy", "err_P_pct": "peak",
         "err_LF": "load factor"}                                        # short names of the six criteria
LABELS = {k: f"{v} (%)" if k != "err_LF" else v for k, v in NAMES.items()}  # names with the unit of the tables
SIGNED = ("err_E_pct", "err_P_pct", "err_LF")                            # gaps shown with their sign


def steps(y):
    """Values repeated for a step drawing over 24 h (96 slots plus the end point)."""
    return np.r_[y, y[-1]]                                               # last value repeated at 24:00


def worst(p, k):
    """Value of a criterion with the seed that is the farthest from zero."""
    a, b = p["criteria_seed_1"][k], p["criteria_seed_2"][k]              # value with each seed
    return a if abs(a) >= abs(b) else b


def shown(k, v, sign=False):
    """Value of a criterion in the unit of the tables: % with one decimal, load factor with two."""
    if k == "err_LF":                                                    # load factor, without unit
        return f"{v:+.2f}" if sign else f"{v:.2f}"
    x = v if k in ("err_E_pct", "err_P_pct") else 100 * v                # NRMSE, LDC and FFT are shares
    return f"{x:+.1f}" if sign else f"{x:.1f}"


def criterion_text(p, k):
    """A criterion for the title of a plate (worst of the two seeds), with the sampling error of the target."""
    v = worst(p, k)                                                      # value with the worst seed
    unit = "" if k == "err_LF" else " %"                                 # load factor without unit
    return f"{NAMES[k]} {shown(k, v, k in SIGNED)}{unit} (sampling error up to {shown(k, p['chance'][k])}{unit})"


# ---------------------------------------------------------------------------------------------
# 4.1 One plate per model
# ---------------------------------------------------------------------------------------------
def plate(name):
    """Title: client, appliance, period, season, nameplate, days, and the six criteria with the sampling error
    of the target (worst of the two seeds). Panels: (a) target (area), 90 % band of the sampling error
    and RAMP model (dashed, first seed); (b) windows and cycle ranges; (c) model minus target against the
    band; (d) load duration curve; (e) amplitudes of the first ten daily harmonics, 2 |FFT| / 96."""
    p = json.loads((config.CALIBRATION / f"{name}.json").read_text())   # result file of the model
    sim = np.load(config.CALIBRATION / f"{name}_profile.npy")           # simulated profile, first seed
    noise = np.load(config.TARGETS / "noise" / f"{name}.npz")           # target and its band (step 1.3)
    y = noise["target"]                                                  # mean day of the target
    h = np.arange(97) / 4                                                # hours 0 to 24
    fig = plt.figure(figsize=(10, 9.8), layout="constrained")            # one tall figure
    grid = fig.add_gridspec(4, 2, height_ratios=[3, 0.8, 1.3, 2])        # four rows of panels
    plate_w = f"{p['nameplate_W']:,.0f}".replace(",", " ")               # nameplate with a thousands space
    # Period of the target with its season (the name of a seasonal target already holds its season)
    when = p["period"] if config.TARGET_UNIT == "season" else f"{p['period']} ({p['season']})"
    fig.suptitle(f"{p['client']}, {config.FAMILY_NAMES[p['family']]}, {when}: "
                 f"power {plate_w} W (nameplate), {p['retained_days']} days ({p['running_days']} running)\n"
                 + ",\n".join(", ".join(criterion_text(p, k) for k in config.CRITERIA[i:i + 2])
                              for i in (0, 2, 4)),                       # two criteria a line
                 fontsize=10.5, x=0.01, ha="left")                       # title of the plate
    a = fig.add_subplot(grid[0, :])                                      # (a) daily profile
    a.fill_between(h, 0, steps(y), step="post", color=config.AREA, lw=0)   # area of the target
    a.fill_between(h, steps(noise["low"]), steps(noise["high"]), step="post", color=config.BAND, alpha=0.35, lw=0,
                   label="90 % band of the sampling error")          # band of the target
    a.step(h, steps(y), where="post", color=config.MEASURED, lw=1.6, label="target (measured mean day)")
    a.step(h, steps(sim), where="post", color=config.MODEL, lw=1.8, ls="--", label="RAMP model")
    a.set_xlim(0, 24)
    a.set_ylim(0, 1.3 * max(y.max(), sim.max(), noise["high"].max()))    # room for the legend
    a.set_ylabel("power (W)")                                            # label of the vertical axis
    a.set_title("(a) daily profile", loc="left")                         # title of the panel
    a.legend(ncol=3, loc="upper left", frameon=False)                    # legend above the curves
    a.tick_params(labelbottom=False)                                     # hours under panel (c) only
    b = fig.add_subplot(grid[1, :], sharex=a)                            # (b) windows and cycle ranges
    n = len(p["cycles"])
    for w in p["windows"]:                                               # windows on the top row
        b.barh(n, (w[1] - w[0]) / 60, left=w[0] / 60, height=0.6, color="0.55")   # one grey bar per window
    for k, cycle in enumerate(p["cycles"]):                              # ranges of each cycle below
        for w in cycle["ranges"]:                                        # ranges of the cycle
            b.barh(n - 1 - k, (w[1] - w[0]) / 60, left=w[0] / 60, height=0.6, color=config.CYCLE_COLOURS[k])
    b.set_yticks(range(n, -1, -1), ["windows"] + [f"cycle {k + 1}" for k in range(n)], fontsize=9)
    b.grid(False)                                                        # no grid in this panel
    b.tick_params(labelbottom=False)                                     # hours under panel (c) only
    b.set_title("(b) RAMP windows and cycle ranges", loc="left")         # title of the panel
    c = fig.add_subplot(grid[2, :], sharex=a)                            # (c) model minus target
    gap = sim - y                                                        # model minus target (W)
    c.fill_between(h, steps(noise["low"] - y), steps(noise["high"] - y), step="post", color=config.BAND,
                   alpha=0.35, lw=0)                                     # band around zero
    c.bar(np.arange(96) / 4, gap, width=0.25, align="edge", color=np.where(gap >= 0, config.ABOVE, config.BELOW))
    c.axhline(0, color="black", lw=0.8)
    c.set_ylabel("gap (W)")                                              # label of the vertical axis
    c.set_xlabel("hour of the day")                                      # label of the horizontal axis
    c.set_xticks(range(0, 25, 3))                                        # a tick every 3 hours
    c.set_title("(c) model minus target", loc="left")                    # title of the panel
    c.legend(handles=[Patch(color=config.ABOVE, label="model above"), Patch(color=config.BELOW, label="model below"),
                      Patch(color=config.BAND, alpha=0.35, label="90 % band of the sampling error")], ncol=3,
             loc="lower right", bbox_to_anchor=(1, 1.0), frameon=False)  # legend of the colours
    d = fig.add_subplot(grid[3, 0])                                      # (d) load duration curve
    x = np.arange(1, 97) / 4                                             # cumulative duration (h)
    d.fill_between(x, 0, np.sort(y)[::-1], color=config.AREA, lw=0)      # area of the sorted target
    d.plot(x, np.sort(y)[::-1], color=config.MEASURED, lw=1.6, label="target")   # sorted target
    d.plot(x, np.sort(sim)[::-1], color=config.MODEL, lw=1.8, ls="--", label="RAMP model")   # sorted model
    d.set_xlabel("cumulative duration (h)")                              # label of the horizontal axis
    d.set_ylabel("power (W)")                                            # label of the vertical axis
    d.set_xlim(0, 24)
    d.set_ylim(bottom=0)                                                 # power axis from zero
    d.set_xticks(range(0, 25, 3))                                        # a tick every 3 hours
    d.set_title("(d) load duration curve", loc="left")                   # title of the panel
    d.legend(frameon=False)                                              # legend of the panel
    e = fig.add_subplot(grid[3, 1])                                      # (e) daily harmonics
    k = np.arange(1, config.HARMONICS + 1)                               # ranks of the harmonics
    e.bar(k - 0.2, 2 * np.abs(np.fft.rfft(y))[k] / 96, width=0.4, color=config.MEASURED, label="target")
    e.bar(k + 0.2, 2 * np.abs(np.fft.rfft(sim))[k] / 96, width=0.4, color=config.MODEL, label="RAMP model")
    e.set_xticks(k)                                                      # one tick per rank
    e.set_xlabel("harmonic rank (period 24 h / rank)")                   # label of the horizontal axis
    e.set_ylabel("amplitude (W)")                                        # label of the vertical axis
    e.set_title("(e) daily harmonics", loc="left")                       # title of the panel
    e.legend(frameon=False)                                              # legend of the panel
    fig.savefig(config.FIGURES / "plates" / f"{name}.png")               # writing of the figure
    plt.close(fig)                                                       # memory of the figure freed


# ---------------------------------------------------------------------------------------------
# 4.2 and 4.3 Seasonality
# ---------------------------------------------------------------------------------------------
def panels(n):
    """Figure with one panel per client (four columns) and the list of its panels."""
    rows = int(np.ceil(n / 4))
    fig, axes = plt.subplots(rows, 4, figsize=(16, 3.2 * rows), layout="constrained", squeeze=False)
    for ax in axes.flat[n:]:                                             # panels left over
        ax.set_visible(False)
    return fig, list(axes.flat)


def season_legend(fig, seasons):
    """Legend of the season colours under a figure."""
    fig.legend(handles=[Patch(color=config.SEASON_COLOURS[s], label=s) for s in seasons],
               loc="lower center", ncol=len(seasons), frameon=False, bbox_to_anchor=(0.5, -0.04))


def energy_figure():
    """Figure S1: energy per day of every month (or half-month) and its 90 % interval, one panel per
    client, coloured by season; an open mark for a period with too few running days to be calibrated."""
    t = pd.read_csv(config.ANALYSIS / "monthly.csv")                     # monthly indicators of step 3
    t["date"] = pd.to_datetime(t.period.str[:7]) + pd.to_timedelta(np.where(t.period.str.endswith(("16-31", "16-30")), 15, 0), unit="D")
    clients = [c for f in config.FAMILY_ORDER for c in sorted(t[t.family == f].client.unique())]   # order of the panels
    fig, axes = panels(len(clients))                                     # one panel per client
    for ax, client in zip(axes, clients):
        g = t[t.client == client]
        for _, r in g.iterrows():
            colour = config.SEASON_COLOURS[r.season]                     # colour of its season
            ax.errorbar(r.date, r.kWh_day, yerr=[[r.kWh_day - r.kWh_day_low], [r.kWh_day_high - r.kWh_day]],
                        fmt="o", color=colour, mfc=colour if r.status == "to calibrate" else "white", ms=5, capsize=2)
        ax.set_title(f"{client} ({config.FAMILY_NAMES[g.family.iloc[0]]})", loc="left", fontsize=10)
        ax.set_ylabel("energy (kWh/day)")                                # label of the vertical axis
        ax.set_ylim(bottom=0)                                            # energy axis from zero
        ax.tick_params(axis="x", labelrotation=45, labelsize=8)          # dates turned to stay readable
    season_legend(fig, [s for s in config.SEASON_COLOURS if s in set(t.season)])   # colours of the seasons
    fig.savefig(config.FIGURES / "S1_energy_per_month.png", bbox_inches="tight")   # writing of the figure
    plt.close(fig)                                                       # memory of the figure freed


def profiles_figure():
    """Figure S2: mean day of every season and year, divided by its energy, with its 90 % band, one panel
    per client; two years of the same season share its colour and differ by the line style."""
    t = pd.read_csv(config.ANALYSIS / "season_profiles.csv")             # normalised mean days of step 3
    fam = pd.read_csv(config.ANALYSIS / "monthly.csv").groupby("client").family.first()   # family of each client
    clients = [c for f in config.FAMILY_ORDER for c in sorted(t.client.unique()) if fam[c] == f]
    fig, axes = panels(len(clients))                                     # one panel per client
    h = np.arange(96) / 4                                                # start hour of each slot
    for ax, client in zip(axes, clients):
        g = t[t.client == client]
        for (season, year), s in g.groupby(["season", "season_year"]):
            colour = config.SEASON_COLOURS[season]                       # colour of the season
            rank = sorted(g[g.season == season].season_year.unique()).index(year)   # 0 for its first year
            ax.fill_between(h, 100 * s.low, 100 * s.high, color=colour, alpha=0.15, lw=0)   # 90 % band of the season
            ax.plot(h, 100 * s.share, color=colour, lw=1.4, ls=["-", "--", ":"][rank],     # one line style per year
                    label=f"{season} {year} ({s.days.iloc[0]} d)")
        ax.set_title(f"{client} ({config.FAMILY_NAMES[fam[client]]})", loc="left", fontsize=10)
        ax.set_xlim(0, 24)
        ax.set_xticks(range(0, 25, 6))                                   # a tick every 6 hours
        ax.set_ylabel("share of the daily energy (%)")                   # label of the vertical axis
        ax.legend(fontsize=7, frameon=False)                             # season-years of the panel
    fig.savefig(config.FIGURES / "S2_mean_day_per_season.png", bbox_inches="tight")   # writing of the figure
    plt.close(fig)                                                       # memory of the figure freed


# ---------------------------------------------------------------------------------------------
# 4.4 Range of each criterion over the models of each appliance
# ---------------------------------------------------------------------------------------------
def criteria_ranges_figure():
    """One panel per criterion, one row per appliance: a bar from the lowest to the highest value over its
    models (worst of the two seeds), a dot at the mean and a tick at the median."""
    m = models()                                                         # table of the models, families in order
    clients = list(dict.fromkeys(m.client))[::-1]                        # appliances, the first one at the top
    fig, axes = plt.subplots(2, 3, figsize=(13, 9.5), sharey=True, layout="constrained")   # one panel per criterion
    for ax, k in zip(axes.flat, config.CRITERIA):                        # each criterion in turn
        scale = 100 if k in ("NRMSE", "LDC_err", "FFT_err") else 1       # shares shown in %
        v = worst_values(m, k) * scale                                   # worst seed of each model
        for i, client in enumerate(clients):                             # one row per appliance
            mine = m.client == client                                    # models of the appliance
            x, colour = v[mine], config.FAMILY_COLOURS[m[mine].family.iloc[0]]   # its values and its colour
            ax.plot([x.min(), x.max()], [i, i], color=colour, lw=2, solid_capstyle="round")   # bar from the lowest to the highest value
            ax.plot(x.mean(), i, "o", color=colour, ms=7, mec="white", mew=1.5)   # dot at the mean
            ax.plot(x.median(), i, "|", color=config.MEASURED, ms=12, mew=1.6)    # tick at the median
        if k in SIGNED:                                                  # signed criterion
            ax.axvline(0, color=config.BAND, lw=0.8)
        else:                                                            # criterion never negative
            ax.set_xlim(left=0)
        ax.set_title(NAMES[k], loc="left")                               # name of the criterion
        ax.set_xlabel(LABELS[k])                                         # unit of the criterion
        ax.set_yticks(range(len(clients)), clients)                      # names of the appliances
        ax.grid(axis="y", visible=False)
    handles = [Line2D([], [], color=config.FAMILY_COLOURS[f], lw=2, label=config.FAMILY_NAMES[f]) for f in config.FAMILY_ORDER]
    handles += [Line2D([], [], color=config.BAND, marker="o", ls="", ms=7, label="mean"),
                Line2D([], [], color=config.MEASURED, marker="|", ls="", ms=12, mew=1.6, label="median")]
    fig.legend(handles=handles, loc="outside lower center", ncol=6, frameon=False)   # legend under the panels
    unit = "seasons" if config.TARGET_UNIT == "season" else "months"     # unit of the models
    fig.suptitle(f"Range of each criterion over the {unit} of each appliance (worst of the two seeds)",
                 x=0.01, ha="left", fontsize=11)                         # title of the figure
    fig.savefig(config.FIGURES / "criteria_ranges.png", bbox_inches="tight")   # writing of the figure
    plt.close(fig)                                                       # memory of the figure freed


# ---------------------------------------------------------------------------------------------
# Tables shown in the notebook of the results
# ---------------------------------------------------------------------------------------------
def models():
    """Table of the models of step 3, in the order of the families, clients and periods."""
    m = pd.read_csv(config.CALIBRATION / "models.csv")                   # table of the models
    m["family_rank"] = m.family.map({f: i for i, f in enumerate(config.FAMILY_ORDER)})   # order of the families
    return m.sort_values(["family_rank", "client", "period"]).drop(columns="family_rank")


def identity(client):
    """One line per client: appliance, site, nameplate, period studied and number of models."""
    m = models()                                                         # table of the models
    g, info = m[m.client == client], common.clients().loc[client]        # models and appliance of the client
    return pd.DataFrame([{"PUE": client, "family": config.FAMILY_NAMES[info.family], "site": info.site,
                          "nameplate (W)": g.nameplate_W.iloc[0], "first period": g.period.min(),
                          "last period": g.period.max(), "models": len(g)}]).set_index("PUE")


def worst_values(m, k):
    """Value of a criterion with the seed that is the farthest from zero, for each model of a table."""
    a, b = m[f"{k}_seed_1"], m[f"{k}_seed_2"]                            # value with each seed
    return a.where(a.abs() >= b.abs(), b)


def criteria_table(client):
    """Criteria of the monthly models of a client: one row per month with, for each criterion, the value of the
    model (worst of the two seeds) next to the sampling error of the target; last rows, over the months: least,
    mean, median and largest of the absolute values of the model."""
    m = models()[lambda d: d.client == client].reset_index(drop=True)    # models of the client, in time order
    keys = config.CRITERIA
    columns = ([("month", "season"), ("month", "days")]
               + [(LABELS[k], s) for k in keys for s in ("model", "sampling error")])
    w = {k: worst_values(m, k) for k in keys}                            # worst value of each criterion
    rows = {}                                                            # one row per month, then the summary
    for i, r in m.iterrows():                                            # each model of the client
        cells = [r.season, str(r.retained_days)]                         # season and days of the month
        for k in keys:                                                   # value and sampling error of each criterion
            cells += [shown(k, w[k][i], k in SIGNED), shown(k, r[f"{k}_chance"])]
        rows[r.period] = cells                                           # row of the month
    for label, f in {"least of |model|": "min", "mean of |model|": "mean", "median of |model|": "median",
                     "largest of |model|": "max"}.items():               # summary over the months
        rows[label] = ["", ""] + [c for k in keys for c in (shown(k, w[k].abs().agg(f)), "")]
    return pd.DataFrame.from_dict(rows, orient="index", columns=pd.MultiIndex.from_tuples(columns))


def hours(minutes):
    """A time of the day given in minutes, as h:mm (1440 gives 24:00)."""
    return f"{minutes // 60}:{minutes % 60:02d}"


def spans(ranges):
    """Time ranges given in minutes, as h:mm-h:mm separated by commas."""
    return ", ".join(f"{hours(a)}-{hours(b)}" for a, b in ranges)


def ramp_table(client):
    """RAMP parameters of the models of an appliance, one row per period: windows, func_time, func_cycle,
    occasional_use, random_var_w and continuous_duty_cycle, then for each cycle i its times t_i1 and t_i2, its power
    p_i2 and its ranges cw_i1 and cw_i2 (p_i1 of every cycle is power, the nameplate)."""
    rows = {}                                                            # one row per model
    for path in sorted(config.CALIBRATION.glob(f"{client}__*.json")):   # each model of the appliance
        p = json.loads(path.read_text())                                 # result file of the model
        cells = {("", "windows"): spans(p["windows"]), ("", "func_time (min)"): p["func_time"],
                 ("", "func_cycle (min)"): p["func_cycle"], ("", "occasional_use"): p["occasional_use"],
                 ("", "random_var_w"): p["random_var_w"], ("", "continuous_duty_cycle"): p["continuous"]}   # settings of the appliance
        for k, c in enumerate(p["cycles"], start=1):                     # each cycle in turn
            cells.update({(f"cycle {k}", f"t_{k}1 + t_{k}2 (min)"): f"{c['t1']} + {c['t2']}", (f"cycle {k}", f"p_{k}2 (W)"): c["p2"],
                          (f"cycle {k}", f"cw_{k}1, cw_{k}2"): spans(c["ranges"])})  # times, p_i2 and ranges of the cycle
        rows[p["period"] + (f", {p['fleet']}" if p["fleet"] else "")] = cells   # row named by its period
    t = pd.DataFrame.from_dict(rows, orient="index")                     # table of the models
    t.columns = pd.MultiIndex.from_tuples(t.columns)                     # two levels of headings
    return t


def established(found, tariff):
    """Reading of a change between two seasons: not interpreted when a tariff drop lies between them."""
    return "not interpreted (tariff drop)" if tariff else ("yes" if found else "no")


def season_changes():
    """Table S1, seasons that follow each other at an appliance: days, energy per day of each season, change of
    the energy, share of the energy used at other hours, and whether each change is established."""
    t = pd.read_csv(config.ANALYSIS / "season_comparisons.csv")         # comparisons of step 3.4
    return pd.DataFrame({"PUE": t.client, "seasons compared": t.season_a + " → " + t.season_b,
                         "days": t.days_a.astype(str) + " / " + t.days_b.astype(str),
                         "kWh per day": [f"{a:.2f} → {b:.2f}" for a, b in zip(t.kWh_day_a, t.kWh_day_b)],
                         "energy change (%)": t.gap_pct.round(0).astype(int),
                         "energy change established": [established(e, f) for e, f in zip(t.energy_established, t.tariff)],
                         "energy at other hours (%)": (100 * t.hours_moved).round(1),
                         "change of hours established": [established(h, f) for h, f in zip(t.hours_established, t.tariff)]
                         }).set_index("PUE")


def year_changes():
    """Table S2, same month of two consecutive years at an appliance: energy per day of each year and change."""
    t = pd.read_csv(config.ANALYSIS / "year_pairs.csv")                  # pairs of step 3.5
    return pd.DataFrame({"PUE": t.client, "months compared": t["first"] + " → " + t["second"],
                         "kWh per day": [f"{a:.2f} → {b:.2f}" for a, b in zip(t.kWh_day_first, t.kWh_day_second)],
                         "change (%)": t.change_pct.round(1)}).set_index("PUE")


def show_plate(name):
    """Plate of one model, in the notebook."""
    from IPython.display import Image, display                           # display in the notebook
    display(Image(filename=str(config.FIGURES / "plates" / f"{name}.png"), width=900))


def month_card(name):
    """Criteria of one model: for each criterion, the value of the model (worst of the two seeds) next to the
    sampling error of its target."""
    r = models().set_index("name").loc[name]                             # row of the model
    rows = []                                                            # one row per criterion
    for k in config.CRITERIA:
        v = worst_values(pd.DataFrame([r]), k).iloc[0]                   # worst of the two seeds
        rows.append({"criterion": LABELS[k], "model": shown(k, v, k in SIGNED), "sampling error": shown(k, r[f"{k}_chance"])})
    return pd.DataFrame(rows).set_index("criterion")


def sampling_error_summary():
    """Sampling error over all the models, per family: for each criterion, its median and largest value."""
    m = models()                                                         # table of the models
    rows = []                                                            # one row per family and criterion
    for fam in config.FAMILY_ORDER:
        g = m[m.family == fam]
        for k in config.CRITERIA:
            q = g[f"{k}_chance"]                                         # sampling error of its targets
            rows.append({"family": config.FAMILY_NAMES[fam], "criterion": LABELS[k],
                         "median sampling error": shown(k, q.median()), "largest sampling error": shown(k, q.max())})
    return pd.DataFrame(rows).set_index(["family", "criterion"])


def criteria_summary():
    """Variation of each criterion over the models of each family: least, mean, median and largest of the
    absolute values (worst of the two seeds)."""
    m = models()                                                         # table of the models
    rows = []                                                            # one row per family and criterion
    for fam in config.FAMILY_ORDER:
        g = m[m.family == fam]
        for k in config.CRITERIA:
            v = worst_values(g, k).abs()                                 # worst seed, absolute value
            rows.append({"family": config.FAMILY_NAMES[fam], "models": len(g), "criterion": LABELS[k],
                         "least": shown(k, v.min()), "mean": shown(k, v.mean()), "median": shown(k, v.median()),
                         "largest": shown(k, v.max())})
    return pd.DataFrame(rows).set_index(["family", "criterion"])


if __name__ == "__main__":
    (config.FIGURES / "plates").mkdir(parents=True, exist_ok=True)       # folder of the plates
    for path in sorted(config.CALIBRATION.glob("*.json")):
        plate(path.stem)                                                 # 4.1 its plate
    print("plates written:", len(list((config.FIGURES / "plates").glob("*.png"))))
    criteria_ranges_figure()                                             # 4.4 range of each criterion
    if config.TARGET_UNIT == "month":                                    # S1 and S2 built on the monthly targets
        energy_figure()                                                  # 4.2 figure S1
        profiles_figure()                                                # 4.3 figure S2
        print("figures S1 and S2 written")
