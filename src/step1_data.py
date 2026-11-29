"""Step 1: from the meter series to the targets to calibrate.

Clean days of 96 slots (1.1); running days, out-of-service periods, monthly (or seasonal) targets and DBSCAN (1.2);
sampling error of each target and thresholds of the note J (1.3); p_i2 of RAMP measured at the meter (1.4).
Run: python src/step1_data.py   (python src/step1_data.py --help for the options)"""
import config                                      # settings of the method (first, before numpy)
import argparse                                    # reading of the command-line options
import zlib                                        # number computed from a text, for the seed of a target
from pathlib import Path                           # paths of files and folders
import numpy as np                                 # numerical arrays and calculations
import pandas as pd                                # tables of data (DataFrame)
from sklearn.cluster import DBSCAN                 # density-based clustering
from sklearn.decomposition import PCA              # principal component analysis
from sklearn.preprocessing import StandardScaler   # centring and scaling of each column
import common                                      # tools shared by the steps

BEFORE_START = "before the study start"            # register label of a day before the study


# ---------------------------------------------------------------------------------------------
# 1.1 Clean days
# ---------------------------------------------------------------------------------------------
def fill_short_gaps(grid):
    """Linear interpolation of the gaps of at most MAX_GAP_MIN minutes; longer gaps left empty."""
    limit = config.MAX_GAP_MIN // config.SLOT_MIN                       # longest gap in slots
    gap = grid.isna()                                                   # True for an empty slot
    length = gap.groupby((gap != gap.shift()).cumsum()).transform("sum")  # length of the run of each slot
    return grid.interpolate(limit_area="inside").where(~gap | (length <= limit))  # short runs filled only


def client_days(client, info):
    """Kept days of one client, and the register of every day with the reason of a rejection."""
    d = pd.read_csv(config.DATA / info.family / client / f"{client}.csv", low_memory=False)  # meter series of the client
    d["t"] = pd.to_datetime(d["t"], utc=True).dt.tz_convert(config.LOCAL_TIME)   # readings converted to the local time of Benin
    d = d[d["duration_s"].isna() | (d["duration_s"] <= config.MAX_RECORD_S)]    # records of at most 15 min
    d = d.sort_values("t").drop_duplicates(subset="t").set_index("t")    # time order, without duplicates
    p = pd.to_numeric(d["true_power_avg"], errors="coerce")              # power, unreadable values empty
    v = pd.to_numeric(d["voltage_avg"], errors="coerce")                 # voltage of each reading
    off = v.notna() & (v < config.SUPPLY_OFF_V)                          # readings taken without supply voltage
    p = p.mask(off)                                                      # unknown power there, not zero
    step = f"{config.SLOT_MIN}min"                                       # length of a slot, as a pandas text
    filled = fill_short_gaps(p.resample(step).mean())                    # mean power of each slot, short gaps filled
    off_slots = off.resample(step).max().fillna(False)                   # quarter-hours with a reading without supply
    days, register = [], []                                              # kept days, and every day
    for day, block in filled.groupby(filled.index.normalize()):         # one block of slots per date
        # The 96 slots of the day, with an empty value for a slot without any record
        b = block.reindex(pd.date_range(day, periods=config.SLOTS_PER_DAY, freq=step, tz=config.LOCAL_TIME))
        holes = b.isna().astype(int)                                     # 1 for an empty slot, 0 otherwise
        if str(day.date()) < info.study_start:                           # day before the study
            reason = BEFORE_START                                        # reason of the rejection
        elif holes.sum() > 0:                                            # day with an empty slot left
            reason = f"gap of more than {config.MAX_GAP_MIN} min"        # reason of the rejection
        else:                                                            # complete day
            reason = ""                                                  # no reason: day kept
        vals = b.to_numpy(float)                                         # the 96 powers of the day
        # One line of the register: date, gaps, supply, decision, energy and peak of the day
        register.append({"day": str(day.date()), "empty_slots": int(holes.sum()),
                         "slots_without_supply": int(off_slots.reindex(b.index, fill_value=False).sum()),
                         "kept": reason == "", "reason": reason, "energy_kWh": float(np.nansum(vals) * 0.25 / 1000),
                         "peak_W": float(np.nanmax(vals)) if reason == "" else np.nan})
        if reason == "":                                                 # 96 values kept for a kept day only
            days.append([str(day.date())] + list(vals))                  # date and the 96 powers
    return pd.DataFrame(days, columns=["day"] + config.SLOTS), pd.DataFrame(register)


def clean_days(out):
    """Sub-step 1.1 for every client: day files and registers."""
    for folder in ("days", "registers"):                                 # the two output folders
        (out / folder).mkdir(parents=True, exist_ok=True)
    for client, info in common.clients().iterrows():                    # each client in turn
        days, register = client_days(client, info)                       # cleaning of one client
        days.to_csv(out / "days" / f"{client}.csv", index=False)         # kept days of the client
        register.to_csv(out / "registers" / f"{client}_days.csv", index=False)   # register of the client
        studied = register[register.reason != BEFORE_START]              # days of the study period
        print(f"{client:8s} start {info.study_start}  {len(studied):>4d} studied days  "
              f"{int(studied.kept.sum()):>4d} kept  rejected {100 * (1 - studied.kept.mean()):4.1f} %", flush=True)


# ---------------------------------------------------------------------------------------------
# 1.2 Monthly targets and selection of the days by DBSCAN
# ---------------------------------------------------------------------------------------------
def runs(flag):
    """Number of each run of equal consecutive values (1, 2, 3, ...)."""
    s = pd.Series(flag)                                                  # values as a pandas series
    return (s != s.shift()).cumsum()                                     # +1 at each change of value


def out_of_service(days, running):
    """True for the days of a run of at least OUT_OF_SERVICE_DAYS days without running."""
    dates = pd.to_datetime(pd.Series(days))                              # dates of the clean days
    span = dates.groupby(runs(running)).transform(lambda x: (x.max() - x.min()).days + 1)  # calendar days covered by each run
    return (~running & (span >= config.OUT_OF_SERVICE_DAYS)).to_numpy()  # long runs without running


def constant_state(client, info):
    """Records of a client in slots of constant state (mean current at least FULL_SLOT_SHARE of the maximum
    current), supply on, power above zero, within the operating period, with their local day and fleet."""
    d = pd.read_csv(config.DATA / info.family / client / f"{client}.csv",   # five useful columns only
                    usecols=["t", "true_power_avg", "current_max", "current_avg", "voltage_avg"])
    d["day"] = (pd.to_datetime(d.t, utc=True, format="mixed")
                .dt.tz_convert(config.LOCAL_TIME).dt.strftime("%Y-%m-%d"))  # local date of each record
    d = d[(d.voltage_avg > config.SUPPLY_OFF_V) & (d.true_power_avg > 0)]   # supply on and power above zero
    if pd.notna(info.active_from):                                       # appliance used part of the time only
        d = d[(d.day >= info.active_from) & (d.day <= info.active_to)]   # records of its operating period
    d["fleet"] = [common.fleet(info, day).split(" ")[0] for day in d.day]   # "before", "since" or ""
    return d[d.current_avg >= config.FULL_SLOT_SHARE * d.current_max]   # slots of constant state


def otsu_two_cuts(x):
    """The two thresholds that split the values into the three most distinct groups (Otsu's method with two
    thresholds). Every pair of histogram edges is tried; the distinctness of a pair is the sum, over the three
    groups, of (count of the group) x (gap between the mean of the group and the overall mean)^2."""
    h, edges = np.histogram(x, config.OTSU_BINS)                         # counts of the histogram, bin by bin
    centres = 0.5 * (edges[1:] + edges[:-1])                             # middle of each bin
    n, s = np.cumsum(h), np.cumsum(h * centres)                          # counts and sums up to each bin
    mean = s[-1] / n[-1]                                                 # mean of all the values
    best, cuts = -1.0, None                                              # best distinctness and its pair
    for i in range(len(h) - 2):                                          # last bin of the low group
        for j in range(i + 1, len(h) - 1):                               # last bin of the middle group
            counts = (n[i], n[j] - n[i], n[-1] - n[j])                   # counts of the three groups
            sums = (s[i], s[j] - s[i], s[-1] - s[j])                     # sums of the three groups
            if min(counts) == 0:                                         # an empty group: not a split
                continue
            score = sum(c * (t / c - mean) ** 2 for c, t in zip(counts, sums))   # distinctness of the pair
            if score > best:                                             # best pair so far
                best, cuts = score, (edges[i + 1], edges[j + 1])
    return cuts


def running_threshold(client, info):
    """Running threshold of a client (W), computed from its own meter series: Otsu's cut of the logarithm of the
    powers of its slots of constant state, between the low group (nothing running) and the running group. With
    three groups (column running_groups: other loads behind the meter), the upper of the two cuts. Returns the
    threshold and the separability of the cut."""
    x = np.log10(constant_state(client, info).true_power_avg.to_numpy())   # logarithm of the powers
    three = pd.notna(info.running_groups) and int(info.running_groups) == 3   # three groups asked for
    cut = otsu_two_cuts(x)[1] if three else otsu_threshold(x)            # cut on the logarithm of the powers
    return float(10 ** cut), separability(x, cut)                        # threshold (W) and separability


def separability(x, cut):
    """Otsu's separability of a cut: share of the variance of the values explained by the two groups it makes
    (close to 1 for two well-separated groups, 0.75 for values spread evenly)."""
    low, high = x[x < cut], x[x >= cut]                                  # low and high groups of the cut
    return float(len(low) * len(high) / len(x) ** 2 * (low.mean() - high.mean()) ** 2 / x.var())


def feature_space(X):
    """Nine numbers per day: principal components of its shape and six descriptors.

    Shape: the day divided by its own peak. Descriptors: energy, peak, load factor, time of the peak
    (sine and cosine, so that 23:45 sits next to 0:00) and daytime share of the energy. Each column is
    centred and divided by its standard deviation, so that no unit weighs more than another."""
    peak = X.max(axis=1)                                                 # peak of each day (W)
    shape = X / np.where(peak > 0, peak, 1.0)[:, None]                   # day divided by its own peak
    n = min(config.PCA_COMPONENTS, len(X) - 1)                           # components, fewer than the days
    components = PCA(n_components=n, random_state=0).fit_transform(shape)  # notes of each day on the components
    total = X.sum(axis=1)                                                # sum of the 96 values of each day
    angle = X.argmax(axis=1) * 2 * np.pi / 96                            # time of the peak, as an angle
    a, b = config.DESCRIPTOR_DAY                                         # slots of 6:00 and 18:00
    descriptors = np.column_stack([                                      # six descriptors, one column each
        total * 0.25 / 1000.0,                                           # daily energy (kWh)
        peak,                                                            # peak (W)
        np.divide(X.mean(axis=1), peak, out=np.zeros(len(X)), where=peak > 0),   # load factor
        np.sin(angle), np.cos(angle),                                    # time of the peak, on a circle
        np.divide(X[:, a:b].sum(axis=1), total, out=np.zeros(len(X)), where=total > 0)])  # daytime share
    return np.hstack([components, StandardScaler().fit_transform(descriptors)])   # all the columns together


def dbscan(X):
    """DBSCAN label of each day (-1 for an atypical day) and the radius used (knee of the sorted
    distances to the nearest neighbours)."""
    k = config.DBSCAN_MIN_SAMPLES                                        # days of a dense neighbourhood
    if len(X) <= k:                                                      # too few days for DBSCAN
        return np.zeros(len(X), int), np.nan                             # every day in one group
    F = feature_space(X)                                                 # coordinates of each day
    pairwise = np.linalg.norm(F[:, None] - F[None, :], axis=2)           # distance between every pair of days
    d = np.sort(np.sort(pairwise, axis=1)[:, k - 1])                     # distance to the (k-1)th neighbour, sorted
    x = np.linspace(0, 1, len(d))                                        # horizontal axis from 0 to 1
    y = (d - d[0]) / max(d[-1] - d[0], 1e-12)                            # vertical axis from 0 to 1
    eps = max(float(d[np.argmax(x - y)]), 1e-6)                          # point farthest below the chord
    labels = DBSCAN(eps=eps * (1 + config.EPS_MARGIN), min_samples=k).fit_predict(F)   # a day at exactly eps counted
    return labels, eps


def status_of(info, fleet_name, season, n_running):
    """Status of a target in service: to calibrate, or the reason why not."""
    if config.TARGET_UNIT == "season" and season == config.OUTSIDE_SEASONS:   # days outside the calendar
        return config.OUTSIDE_SEASONS                                    # no seasonal target for them
    if pd.isna(common.nameplate(info, fleet_name)):                      # appliance of unknown nameplate
        return "nameplate unknown"
    if n_running < config.MIN_RUNNING_DAYS:                              # too few running days
        return f"fewer than {config.MIN_RUNNING_DAYS} running days"
    return "to calibrate"


def select_days(out):
    """Sub-step 1.2: one target per client and month of each year (half-month where a season starts at
    the 15th), or per client and season of each year with TARGET_UNIT "season", its days in service and
    its retained days."""
    (out / "fates").mkdir(exist_ok=True)                                 # folder of the day fates
    summary, stops, thresholds = [], [], []                              # rows of the three output tables
    for client, info in common.clients().iterrows():                     # each client in turn
        # Clean days of the client, in date order
        fate = pd.read_csv(out / "days" / f"{client}.csv").sort_values("day").reset_index(drop=True)
        X_all = fate[config.SLOTS].to_numpy(float)                       # the 96 powers of every clean day
        own = info.running_threshold_W                                   # threshold set by hand, if any
        base, eta = running_threshold(client, info) if pd.isna(own) else (float(own), np.nan)   # running threshold (W) and separability of its cut
        how = ("set by hand" if pd.notna(own) else
               f"Otsu, {3 if pd.notna(info.running_groups) and int(info.running_groups) == 3 else 2} groups")
        thresholds.append({"client": client, "how": how, "running_threshold_W": round(base, 1),
                           "separability": round(eta, 3)})                # threshold and separability of the cut
        threshold = config.RUNNING_FACTOR * base                         # threshold of this run
        fate["running"] = X_all.max(axis=1) >= threshold                 # day with the appliance running
        fate["out_of_service"] = out_of_service(fate.day, fate.running.to_numpy())   # days of long stops, out of service
        if pd.notna(info.active_from):                                   # appliance used part of the time only
            fate.loc[(fate.day < info.active_from) | (fate.day > info.active_to), "out_of_service"] = True
        fate["fleet"] = [common.fleet(info, d) for d in fate.day]        # fleet of each day
        fate["period"] = [common.period_of(info.site, d) for d in fate.day]   # month or half-month of each day
        fate[["season", "season_year"]] = [common.season_of(info.site, d) for d in fate.day]   # season of each day
        fate["target"] = [p if f == "" else f"{p} | {f}" for p, f in zip(fate.period, fate.fleet)]  # name of the target of each day
        fate["cluster"], fate["retained"] = -2, False                    # defaults, -2 = not in service
        for start, end, n in step_periods(list(fate.day), fate.out_of_service.to_numpy()):   # each stop in turn
            stops.append({"client": client, "start": start, "end": end, "days": n})
        for target, block in fate.groupby("target"):                     # one target at a time
            service = block[~block.out_of_service]                       # days of the target in service
            # Identity card of the target
            row = {"client": client, "site": info.site, "family": info.family, "target": target,
                   "name": common.target_name(client, target), "period": block.period.iloc[0],
                   "fleet": block.fleet.iloc[0], "season": block.season.iloc[0],
                   "season_year": int(block.season_year.iloc[0]), "days": len(block),
                   "in_service_days": len(service), "first_day": block.day.min(), "last_day": block.day.max()}
            if len(service) == 0:                                        # target without any day in service
                summary.append({**row, "retained_days": 0, "running_days": 0, "status": "out of service"})
                continue
            X = service[config.SLOTS].to_numpy(float)                    # powers of the days in service
            # DBSCAN on the running days only; label -3 for the days without running, kept in the target
            active = service.running.to_numpy()                          # running flag of each day
            label = np.full(len(X), -3)                                  # -3 = day without running
            label[active], eps = dbscan(X[active])                       # labels of the running days
            E = X.sum(axis=1)                                            # energy of each day (W x slots)
            atypical_share = float(E[label == -1].sum() / max(E.sum(), 1e-9))   # energy share of atypical days
            kept_all = atypical_share > config.MAX_ATYPICAL_SHARE        # too much energy: all days kept
            retained = np.ones(len(X), bool) if kept_all else label != -1  # retained days of the target
            kwh = float(X[retained].mean(axis=0).sum() * 0.25 / 1000) if retained.any() else 0.0  # energy of the mean day (kWh)
            n_running = int((retained & active).sum())                  # number of retained running days
            fate.loc[service.index, "cluster"] = label                   # DBSCAN label of each day
            fate.loc[service.index, "retained"] = retained               # retained flag of each day
            # Results of the selection: days, DBSCAN radius, energy and status
            row.update({"retained_days": int(retained.sum()), "running_days": n_running,
                        "atypical_days": int((label == -1).sum()), "eps": eps,
                        "atypical_energy_share": round(atypical_share, 4), "atypical_kept": bool(kept_all),
                        "kWh_day": round(kwh, 3), "status": status_of(info, row["fleet"], row["season"], n_running)})
            summary.append(row)                                          # one row per target
        fate.drop(columns=config.SLOTS).to_csv(out / "fates" / f"{client}.csv", index=False)
    t = pd.DataFrame(summary)                                            # table of the targets
    t.to_csv(out / "targets.csv", index=False)                           # writing of the table of the targets
    pd.DataFrame(stops).to_csv(out / "out_of_service.csv", index=False)  # table of the out-of-service periods
    pd.DataFrame(thresholds).to_csv(out / "running_thresholds.csv", index=False)   # threshold of each client
    print("targets:", len(t), "|", t.status.value_counts().to_dict())    # count of each status


def step_periods(days, flag):
    """Runs of flagged days, as (first day, last day, number of days)."""
    s = pd.Series(flag)                                                  # flags as a pandas series
    r = runs(flag)                                                       # run number of each day
    return [(days[g.index[0]], days[g.index[-1]], len(g)) for _, g in s[s].groupby(r[s])]  # runs of flagged days only


# ---------------------------------------------------------------------------------------------
# 1.3 Sampling error of each target
# ---------------------------------------------------------------------------------------------
def circular_draws(n, rng, draws, length=None, block=None):
    """Day indices of circular block bootstrap draws among n days: blocks of `block` consecutive days
    (BLOCK_DAYS by default), starting anywhere, the last days followed by the first ones; each draw has n days,
    or length days."""
    b, length = block or config.BLOCK_DAYS, length or n                  # days per block, days per draw
    starts = rng.integers(0, n, (draws, int(np.ceil(length / b))))       # random first day of each block
    return ((starts[:, :, None] + np.arange(b)[None, None, :]) % n).reshape(draws, -1)[:, :length]   # blocks of b consecutive days, cut to the length


def draw_means(X, idx, chunk=1000):
    """Mean profile of each draw of days (rows of idx), computed by chunks to spare the memory."""
    return np.vstack([X[idx[i:i + chunk]].mean(axis=1) for i in range(0, len(idx), chunk)])   # one row per draw


def fft_to_pool(D, pm):
    """FFT criterion of each draw mean (rows of D, as targets) against the mean of the pool of days of the
    appliance, scaled to the energy of each draw (as the model)."""
    scale = D.sum(axis=1) / max(pm.sum(), 1e-9)                          # energy ratio of each draw
    A = np.log(np.abs(np.fft.rfft(D, axis=1))[:, 1:config.HARMONICS + 1] + 1.0)   # log amplitudes of the harmonics of the draws
    B = np.log(np.abs(np.fft.rfft(pm))[1:config.HARMONICS + 1][None, :] * scale[:, None] + 1.0)   # pool mean scaled to each draw
    return np.sqrt(((B - A) ** 2).mean(axis=1)) / np.maximum(A.max(axis=1) - A.min(axis=1), 1e-9)


def thresholds_of(X, pool, rng):
    """Sampling error (percentile of the gaps of perfect models, six criteria), thresholds of the
    six criteria and local noise for the note J, and band of the figures.

    X: retained days of the target; pool: retained days of the same appliance and fleet."""
    n, y = len(X), X.mean(axis=0)                                        # days and target profile
    amp = max(float(np.ptp(y)), 1e-9)                                    # amplitude of the target
    N = config.BOOTSTRAP_DRAWS                                           # draws for each use
    ref = draw_means(X, circular_draws(n, rng, N))                       # bootstrap means: local noise and band
    perfect = draw_means(X, circular_draws(n, rng, N))                   # bootstrap means: perfect models
    floor = config.LOCAL_FLOOR * amp                                     # floor of the local noise
    sd_1h = np.maximum(common.smooth(ref - y, 4).std(axis=0), floor)     # local noise over one hour
    sd_2h = np.maximum(common.smooth(ref - y, 8).std(axis=0), floor)     # local noise over two hours
    gaps = common.criteria_rows(np.broadcast_to(y, perfect.shape), perfect).abs()   # gaps of the perfect models
    q = gaps.quantile(config.CHANCE_PERCENTILE / 100)                    # sampling error, six criteria
    elm_1h = (np.abs(common.smooth(perfect - y, 4)) / sd_1h).max(axis=1)  # local shape of the perfect models, 1 h
    elm_2h = (np.abs(common.smooth(perfect - y, 8)) / sd_2h).max(axis=1)  # same over two hours
    pm = pool.mean(axis=0)                                               # mean profile of the pool of the appliance
    D = draw_means(pool, rng.integers(0, len(pool), (N, n)))             # n days drawn from the pool, N times
    D = D[D.max(axis=1) > 0]                                             # draws with some consumption
    q["FFT_err"] = float(np.percentile(fft_to_pool(D, pm), config.CHANCE_PERCENTILE))   # sampling error for the FFT
    T = {k: max(config.NOMINAL[k], float(q[k])) for k in config.CRITERIA}   # thresholds raised by the sampling error
    T.update({k: min(T[k], cap) for k, cap in config.CAPS.items()})      # caps of the NRMSE and the energy
    tp = min(T["err_P_pct"] / 100, config.PEAK_BOUND)                    # peak threshold as a share
    T["err_LF"] = min(config.LF_BOUND, max(config.NOMINAL["err_LF"], (y.mean() / y.max()) * tp / (1 - tp)))
    low, high = np.percentile(ref, config.BAND_PERCENTILES, axis=0)      # band of the sampling error
    arrays = {"target": y, "sd_1h": sd_1h, "sd_2h": sd_2h, "low": low, "high": high}   # saved for later steps
    cols = {**{f"q_{k}": float(q[k]) for k in config.CRITERIA}, **{f"T_{k}": T[k] for k in config.CRITERIA},
            "p95_ELM_1h": float(np.percentile(elm_1h, config.LOCAL_PERCENTILE)),
            "p95_ELM_2h": float(np.percentile(elm_2h, config.LOCAL_PERCENTILE))}
    return cols, arrays


def pool_of(out, client, fleet):
    """Retained days of every target of a client and fleet (the pool of the appliance)."""
    days = pd.read_csv(out / "days" / f"{client}.csv")                   # clean days of the client
    fate = pd.read_csv(out / "fates" / f"{client}.csv").fillna({"fleet": ""})   # fate of each clean day
    kept = fate[fate.retained & (fate.fleet == fleet)]                   # retained days of the fleet
    return kept.merge(days, on="day")[config.SLOTS].to_numpy(float)      # powers of these retained days


def sampling_noise(out):
    """Sub-step 1.3: sampling error and thresholds of every target to calibrate."""
    (out / "noise").mkdir(exist_ok=True)                                 # folder of the noise files
    targets = pd.read_csv(out / "targets.csv", float_precision="round_trip").fillna({"fleet": ""})
    targets = targets.drop(columns=[c for c in targets if c.startswith(("q_", "T_", "p95_", "exact_"))])
    extra = {}                                                           # new columns, per row of the table
    for i, r in targets[targets.status == "to calibrate"].iterrows():    # targets to calibrate only
        X, _ = common.retained_days(out, r)                              # retained days of the target
        # Seed of this target: the noise seed and a number computed from the name of the target
        rng = np.random.default_rng([config.NOISE_SEED, zlib.crc32(r["name"].encode())])
        extra[i], arrays = thresholds_of(X, pool_of(out, r.client, r.fleet), rng)   # sampling error and thresholds
        np.savez(out / "noise" / f"{r['name']}.npz", **arrays)           # arrays of the target
        print(f"{r['name']}: {len(X)} days, NRMSE threshold {extra[i]['T_NRMSE']:.3f}", flush=True)
    pd.concat([targets, pd.DataFrame.from_dict(extra, orient="index")], axis=1).to_csv(
        out / "targets.csv", index=False)                                # new columns on the right


# ---------------------------------------------------------------------------------------------
# 1.4 p_i2 of RAMP (power of the second part of the duty cycles), measured at the meter
# ---------------------------------------------------------------------------------------------
def otsu_threshold(x):
    """Threshold that splits the values into the two most distinct groups (Otsu's method).

    Every edge of a histogram is tried as a cut; the distinctness of a cut is (count of the low group)
    x (count of the high group) x (gap between their means)^2, and the cut with the largest one wins."""
    h, edges = np.histogram(x, config.OTSU_BINS)                         # counts of the histogram, bin by bin
    centres = 0.5 * (edges[1:] + edges[:-1])                             # middle of each bin
    w0, w1 = np.cumsum(h), np.cumsum(h[::-1])[::-1]                      # counts below and above each edge
    m0 = np.cumsum(h * centres) / np.maximum(w0, 1)                      # mean of the low group
    m1 = np.cumsum((h * centres)[::-1])[::-1] / np.maximum(w1, 1)        # mean of the high group
    distinctness = w0[:-1] * w1[1:] * (m0[:-1] - m1[1:]) ** 2            # distinctness of each cut
    return edges[1:][np.argmax(distinctness)]                            # edge of the most distinct cut


def measured_p_i2(out):
    """Sub-step 1.4: p_i2 of RAMP (power of the second part of the duty cycles) measured for every client and fleet,
    the median of the low group of the slots of constant state."""
    rows = []                                                            # one row per client and fleet
    for client, info in common.clients().iterrows():                     # each client in turn
        for fleet, g in constant_state(client, info).groupby("fleet"):   # one fleet at a time
            full = g.true_power_avg.to_numpy()                           # powers of the slots of constant state
            p_i2 = float(np.median(full[full < 10 ** otsu_threshold(np.log10(full))]))   # median of the low group
            rows.append({"client": client, "fleet": fleet, "full_slots": len(full), "p_i2_W": round(p_i2, 1)})
    t = pd.DataFrame(rows)                                               # table of the measured p_i2
    t.to_csv(out / "measured_p_i2.csv", index=False)                     # writing of the table
    print(t.to_string(index=False))                                      # table printed on the screen


# ---------------------------------------------------------------------------------------------
# Order of the sub-steps
# ---------------------------------------------------------------------------------------------
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--parts", default="1,2,3,4", help="sub-steps to run, among 1,2,3,4")
    parser.add_argument("--out", default=str(config.TARGETS), help="output folder (default results/targets)")
    parser.add_argument("--set", action="append", default=[], metavar="NAME=VALUE",
                        help="step 5: change one setting of config.py, for instance --set PCA_COMPONENTS=2")
    args = parser.parse_args()                                           # reading of the options
    for item in args.set:                                                # settings changed for this run
        name, value = item.split("=")                                    # name and new value
        kind = type(getattr(config, name))                               # type of the setting
        if kind not in (int, float, str):                                # only numbers and texts can be changed
            raise SystemExit(f"--set: {name} is not a number or a text")
        setattr(config, name, kind(value))                               # same type as the setting
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    parts = args.parts.split(",")
    if "1" in parts:                                                     # 1.1 clean days
        clean_days(out)
    if "2" in parts:                                                     # 1.2 targets and DBSCAN
        select_days(out)
    if "3" in parts:                                                     # 1.3 sampling error and thresholds
        sampling_noise(out)
    if "4" in parts:                                                     # 1.4 measured p_i2
        measured_p_i2(out)
