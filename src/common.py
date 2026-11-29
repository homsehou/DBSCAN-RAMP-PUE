"""Tools shared by the step files: appliances, calendar, targets, the six criteria and RAMP runs."""
import config                                      # settings of the method (first, before numpy)
import os                                          # null device, for the silence of the engine
import re                                          # regular expressions, for the file names of the targets
import sys                                         # search path of the Python modules
import warnings                                    # silence of the warnings of the engine
from contextlib import redirect_stdout, redirect_stderr   # silence of the messages of the engine
import numpy as np                                 # numerical arrays and calculations
import pandas as pd                                # tables of data (DataFrame)

sys.path.insert(0, str(config.ROOT))               # RAMP engine of this repository (folder ramp/)
from ramp import User, UseCase                     # import possible only after the line above


# ---------------------------------------------------------------------------------------------
# Appliances, calendar and targets
# ---------------------------------------------------------------------------------------------
def clients():
    """Table of the appliances (config/clients.csv), one row per client."""
    return pd.read_csv(config.CLIENTS_FILE, dtype={"fleet_change": str, "active_from": str,
                                                   "active_to": str}).set_index("client")


def fleet(info, day):
    """Fleet of a day: "before <date>" or "since <date>" for a client with a change of appliance, else ""."""
    change = info.fleet_change                                           # date of the change, or empty
    if pd.isna(change):                                                  # appliance never replaced: a single fleet
        return ""                                                        # no fleet name in that case
    return f"before {change}" if day < change else f"since {change}"     # fleet of the day


def nameplate(info, fleet_name):
    """Nameplate (W) of the appliance of a fleet, NaN when it is unknown."""
    return info.nameplate_since_W if str(fleet_name).startswith("since") else info.nameplate_W


def season_of(site, day):
    """Season of a day in the calendar of its site, with the year of the first day of that season."""
    d = pd.Timestamp(day)                                                # the day as a date
    md = d.strftime("%m-%d")                                             # month and day, "MM-DD"
    for name, first, last in config.SEASONS[site]:                      # each season of the site
        if first <= last and first <= md <= last:                       # season inside one calendar year
            return name, d.year                                          # season and its year
        if first > last and (md >= first or md <= last):                 # season over the new year
            return name, d.year if md >= first else d.year - 1          # year of its November
    return config.OUTSIDE_SEASONS, d.year                                # month not classified by the calendar


def season_rank(site, season, year):
    """Rank of a season-year in time, for the seasons that follow each other (consecutive ranks)."""
    starts = sorted(first for _, first, _ in config.SEASONS[site])       # first days of the seasons, in the year
    first = next(f for name, f, _ in config.SEASONS[site] if name == season)   # first day of this season
    return year * len(starts) + starts.index(first)                     # one rank per season and year


def season_label(site, season, year):
    """Name of a season-year: "rainy Jun-Sep 2026", or "dry Nov-Apr 2025-26" for a season over the new year."""
    over = any(name == season and first > last for name, first, last in config.SEASONS[site])   # over the new year
    return f"{season} {year}-{(year + 1) % 100:02d}" if over else f"{season} {year}"


def period_of(site, day):
    """Period of a day: its month ("2025-03"), or its half-month where a season starts at the 15th; with the
    seasonal targets (TARGET_UNIT "season"), its season-year ("dry Nov-Apr 2025-26")."""
    if config.TARGET_UNIT == "season":                                   # one target per season of each year
        return season_label(site, *season_of(site, day))                 # season and year of the day
    d = pd.Timestamp(day)                                                # the day as a date
    month = d.strftime("%Y-%m")                                          # month of the day
    if d.month in config.SPLIT_MONTHS.get(site, ()):                     # month split at the 15th
        return f"{month} 01-15" if d.day <= 15 else f"{month} 16-{d.days_in_month}"
    return month                                                         # target made of the whole month


def target_name(client, target):
    """File-safe name of a target, for instance 0043SAM__2025-07_16-31."""
    return client + "__" + re.sub(r"[^A-Za-z0-9-]+", "_", target).strip("_")   # letters, digits and dashes


def target_table(folder=config.TARGETS):
    """Table of the targets of a folder of step 1, indexed by name."""
    return pd.read_csv(folder / "targets.csv", float_precision="round_trip").set_index("name")


def retained_days(folder, row):
    """Retained days of a target (W, one row per day, in date order) and their running flags."""
    days = pd.read_csv(folder / "days" / f"{row.client}.csv")            # clean days of the client
    fate = pd.read_csv(folder / "fates" / f"{row.client}.csv")           # fate of each clean day
    kept = fate[(fate.target == row.target) & fate.retained]             # retained days of the target
    d = kept.merge(days, on="day").sort_values("day")                    # with their powers, in date order
    return d[config.SLOTS].to_numpy(float), d.running.to_numpy(bool)     # powers and running flags


# ---------------------------------------------------------------------------------------------
# Profiles and criteria
# ---------------------------------------------------------------------------------------------
def smooth(p, n):
    """Moving average over n slots on a circular day (23:45 next to 0:00), along the last axis.

    The average at slot t covers the slots t - n//2 to t + (n - 1)//2, the day being read as a circle."""
    p = np.asarray(p, float)                                             # profile(s) as an array
    shifts = range(-(n // 2), (n - 1) // 2 + 1)                          # slots covered around each slot
    return sum(np.roll(p, -s, axis=-1) for s in shifts) / n             # mean of the shifted copies


def criteria_rows(R, S):
    """The six criteria of each row of S (model) against the same row of R (target), signed.

    R and S: arrays of shape (rows, 96). NRMSE and LDC are divided by the range of the target; FFT
    compares the logarithms of the first ten daily harmonics; energy and peak are in %; the load factor
    of a null profile is 0."""
    R, S = np.atleast_2d(R).astype(float), np.atleast_2d(S).astype(float)   # targets and models as arrays of numbers
    span = np.maximum(R.max(axis=1) - R.min(axis=1), 1e-9)               # range of each target
    h = config.HARMONICS                                                 # number of daily harmonics compared
    A = np.log(np.abs(np.fft.rfft(R, axis=1))[:, 1:h + 1] + 1.0)        # log amplitudes of the targets
    B = np.log(np.abs(np.fft.rfft(S, axis=1))[:, 1:h + 1] + 1.0)        # same for the models
    lf_r = np.divide(R.mean(axis=1), R.max(axis=1), out=np.zeros(len(R)), where=R.max(axis=1) > 0)
    lf_s = np.divide(S.mean(axis=1), S.max(axis=1), out=np.zeros(len(S)), where=S.max(axis=1) > 0)
    return pd.DataFrame({
        "NRMSE": np.sqrt(((S - R) ** 2).mean(axis=1)) / span,           # gap slot by slot
        "LDC_err": np.sqrt(((np.sort(S, axis=1)[:, ::-1] - np.sort(R, axis=1)[:, ::-1]) ** 2).mean(axis=1)) / span,
        "FFT_err": np.sqrt(((B - A) ** 2).mean(axis=1)) / np.maximum(A.max(axis=1) - A.min(axis=1), 1e-9),
        "err_E_pct": 100 * (S.sum(axis=1) - R.sum(axis=1)) / np.maximum(R.sum(axis=1), 1e-9),   # gap of the daily energy (%)
        "err_P_pct": 100 * (S.max(axis=1) - R.max(axis=1)) / np.maximum(R.max(axis=1), 1e-9),   # gap of the peak power (%)
        "err_LF": lf_s - lf_r})                                          # gap of the load factor


def criteria(real, sim):
    """The six criteria of one model profile against one target profile, as a dictionary."""
    return criteria_rows(real, sim).iloc[0].to_dict()                    # first and only row


def shape_terms(real, sim, noise):
    """Local shape (1 h and 2 h, in units of the local noise) and worst one-hour gap, for the note J."""
    r = np.asarray(sim, float) - np.asarray(real, float)                # gap of the model to the target, slot by slot
    return {"ELM_1h": float(np.max(np.abs(smooth(r, 4)) / noise["sd_1h"])),   # worst one-hour gap / noise
            "ELM_2h": float(np.max(np.abs(smooth(r, 8)) / noise["sd_2h"])),   # worst two-hour gap / noise
            "PEL_1h": float(np.max(np.abs(smooth(r, 4))) / max(float(np.ptp(real)), 1e-9))}   # share of the range


# ---------------------------------------------------------------------------------------------
# Thresholds of the note J
# ---------------------------------------------------------------------------------------------
def thresholds(row):
    """Thresholds of the six criteria of a target, from its row of the target table (note J of step 2)."""
    return {k: float(row[f"T_{k}"]) for k in config.CRITERIA}           # thresholds read from the columns T_<criterion>


# ---------------------------------------------------------------------------------------------
# RAMP engine
# ---------------------------------------------------------------------------------------------
def simulate(text, seed, runs):
    """Simulated days (runs x 480 rows of 96 slots) given by the RAMP engine for a declaration.

    text: Python text that defines declare(user); run g uses the seed seed + g."""
    space = {}                                                           # namespace of the declaration
    exec(text, space)                                                    # definition of the function declare(user) of the text
    end = pd.Timestamp(config.SIM_START) + pd.Timedelta(days=config.SIM_DAYS)   # last day of the simulated period
    out = []                                                             # days of each run
    for g in range(runs):                                                # one run per seed
        # Engine run, its messages and warnings silenced
        with open(os.devnull, "w") as sink, redirect_stdout(sink), redirect_stderr(sink), warnings.catch_warnings():
            warnings.simplefilter("ignore")                              # warnings of the engine silenced
            # Use case with its seed (RAMP seeds its random generator with it)
            uc = UseCase(name="pue", date_start=config.SIM_START, date_end=end, random_seed=seed + g)
            user = User(user_name="client", num_users=1)                 # a single user, owner of the appliance
            uc.add_user(user)                                            # user added to the use case
            space["declare"](user)                                       # appliance of the declaration
            minutes = uc.generate_daily_load_profiles(flat=False, continuous=True)  # power of each minute
        # 15-minute means; first day dropped (empty start of the engine)
        out.append(minutes.reshape(config.SIM_DAYS + 1, 96, 15).mean(axis=2)[1:])
    return np.concatenate(out)                                           # all simulated days together
