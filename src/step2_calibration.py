"""Step 2: calibration of the RAMP declaration of one monthly target, at the nameplate power.

Geometries of the target (2.1), candidates ranked by the engine (2.2), realisation at the nameplate
(2.3), shift of the borders and arbitration (2.4), check with two seeds and the six criteria (2.5).
Sub-steps 2.2 to 2.4 simulate with the replica of the engine (replica.py), which gives the same days as
RAMP, faster; the check (2.5) simulates with RAMP itself and records the largest gap of the replica.
Run: python src/step2_calibration.py <target>   (--help for the options)"""
import config                                      # settings of the method (first, before numpy)
import argparse                                    # reading of the command-line options
import itertools                                   # permutations and grids of settings
import json                                        # reading and writing of the result files
from pathlib import Path                           # paths of files and folders
import numpy as np                                 # numerical arrays and calculations
import pandas as pd                                # tables of data (DataFrame)
from scipy.optimize import lsq_linear              # least squares with bounds
import common                                      # tools shared by the steps
import replica                                     # replica of the engine, same days, faster


# ---------------------------------------------------------------------------------------------
# Tools of the sub-steps: target, declaration and objective
# ---------------------------------------------------------------------------------------------
def target_data(folder, name):
    """Everything known about one target: table row, retained days, profile, noise, thresholds, appliance."""
    row = common.target_table(folder).loc[name]                          # row of the target
    info = common.clients().loc[row.client]                              # row of the appliance
    X, running = common.retained_days(folder, row)                       # retained days and running flags
    fleet = "" if pd.isna(row.fleet) else str(row.fleet)                 # fleet of the target, or ""
    plate = float(common.nameplate(info, fleet))                         # nameplate power of the appliance (W)
    p_i2 = pd.read_csv(folder / "measured_p_i2.csv").fillna({"fleet": ""})   # p_i2 measured at step 1.4
    return {"name": name, "row": row, "X": X, "running": running, "y": X.mean(axis=0),
            "noise": dict(np.load(folder / "noise" / f"{name}.npz")),    # noise of step 1.3
            "limits": common.thresholds(row), "family": row.family, "nameplate": plate,
            "nameplate_source": info.nameplate_source,
            "p_i2_measured": float(p_i2[(p_i2.client == row.client) & (p_i2.fleet == fleet.split(" ")[0])].p_i2_W.iloc[0]),
            "header": f"{row.client}, {row.target}: {row.family}, nameplate {plate:g} W."}


def windows_text(windows):
    """Windows of a declaration as RAMP text; a 24 h window is declared as two halves, against a spill
    of the engine over the next day."""
    windows = [[0, 720], [720, 1440]] if windows == [[0, 1440]] else windows   # two halves for 24 h
    return len(windows), ", ".join(f"window_{n}={w}" for n, w in enumerate(windows, start=1))


def appliance_text(name, power, r, n_cycles):
    """Lines of add_appliance and windows of a declaration."""
    n, win = windows_text(r["windows"])                                  # number and text of the windows
    return [f"    app = user.add_appliance(name=\"{name}\", number=1, power={power:g},",
            f"        num_windows={n}, func_time={r['func_time']}, func_cycle={r['func_cycle']},",
            f"        fixed=\"yes\", fixed_cycle={n_cycles}, continuous_duty_cycle={r['continuous']},",
            f"        occasional_use={r['occasional_use']:.3f}, flat=\"no\", thermal_p_var=0,",
            "        time_fraction_random_variability=0, pref_index=0, wd_we_type=2)",
            f"    app.windows(random_var_w={r['random_var_w']}, {win})"]


def declaration(t, r, cycles):
    """RAMP declaration of the target: one appliance at the nameplate, its windows and its cycles."""
    lines = [f"# {t['header']}", "", "", "def declare(user):"]           # heading of the file
    lines += appliance_text(t["family"], t["nameplate"], r, len(cycles))  # lines of the appliance and of its windows
    for i, (c, rg) in enumerate(zip(cycles, r["ranges"]), start=1):      # one specific cycle each
        cw = ", ".join(f"cw{i}{j}={w}" for j, w in enumerate(rg, start=1))   # ranges of the cycle
        lines.append(f"    app.specific_cycle({i}, p_{i}1={t['nameplate']:g}, t_{i}1={c['t1']}, "
                     f"p_{i}2={c['p2']:.1f}, t_{i}2={c['t2']}, r_c{i}=0, {cw})")   # cycle at the nameplate
    return "\n".join(lines) + "\n"                                       # text of the input file


def geometry(e):
    """Windows and ranges (in minutes) of each cycle, read from the labels of the 96 slots."""
    ranges, a = {}, 0                                                    # ranges per cycle, start of a run
    for i in range(1, 97):                                               # end of each run of equal labels
        if i == 96 or e[i] != e[a]:                                      # end of the day or change of label
            if e[a] > 0:                                                 # run inside a cycle
                ranges.setdefault(int(e[a]), []).append([15 * a, 15 * i])  # range [start, end] in minutes
            a = i                                                        # start of the next run
    on = np.r_[False, e > 0, False]                                      # True inside a window
    starts, ends = np.flatnonzero(~on[:-1] & on[1:]), np.flatnonzero(on[:-1] & ~on[1:])  # slots where each window starts and ends
    # Windows, then ranges of each cycle
    return [[15 * int(x), 15 * int(y)] for x, y in zip(starts, ends)], [ranges[k] for k in sorted(ranges)]


def ramp_rules_met(e):
    """True for labels within the RAMP rules: one to three windows, at most two ranges per cycle."""
    windows, ranges = geometry(e)                                        # windows and ranges of the labels
    return 0 < len(windows) <= max(config.N_WINDOWS) and all(len(p) <= config.MAX_RANGES for p in ranges)


def objective(t, sim):
    """J: NRMSE, worst one-hour smoothed gap, local shape beyond its noise threshold, energy gap beyond
    ENERGY_TOLERANCE, and the excess of LDC, FFT, peak and load factor over their thresholds (step 1.3)."""
    y, row = t["y"], t["row"]                                            # target and its row
    m = common.criteria(y, sim)                                          # six criteria of the simulated mean day
    s = common.shape_terms(y, sim, t["noise"])                           # local shape and worst one-hour gap
    # Excess of the local shape over its noise threshold (one and two hours)
    excess = max(0.0, s["ELM_1h"] / row.p95_ELM_1h - 1) + max(0.0, s["ELM_2h"] / row.p95_ELM_2h - 1)
    # Excess of the four criteria not yet in J over their thresholds for the target
    penalty = sum(max(0.0, abs(m[k]) / t["limits"][k] - 1) for k in ("LDC_err", "FFT_err", "err_P_pct", "err_LF"))
    return sum([m["NRMSE"], config.PEL_WEIGHT * s["PEL_1h"], config.LOCAL_WEIGHT * excess,
                config.ENERGY_WEIGHT * max(0.0, abs(m["err_E_pct"]) - config.ENERGY_TOLERANCE),
                config.PENALTY_WEIGHT * penalty])


# ---------------------------------------------------------------------------------------------
# 2.1 Geometries
# ---------------------------------------------------------------------------------------------
def dp_staircase(y, levels, w, max_windows):
    """Best labelling of the slots (0 = outside the windows, k = cycle k) for given levels.

    Cost: sum of w x (y - level)^2. State of the dynamic programme: current label, number of
    ranges already opened by each cycle, number of windows already opened (RAMP rules).
    The function returns the cost and the labels."""
    n, K = len(y), len(levels)                                           # 96 slots, 3 cycles
    v = np.r_[0.0, levels]                                               # level of each label, 0 outside
    P, F = config.MAX_RANGES + 1, max_windows + 1                        # possible counts of ranges and windows
    dims = (K + 1,) + (P,) * K + (F,)                                    # shape of the table of states
    INF = 1e30                                                           # cost of an impossible state
    cost = np.full(dims, INF)                                            # best cost of each state
    back = []                                                            # previous label, for the way back
    for l in range(K + 1):                                               # every label of the first slot
        idx = [l] + [0] * K + [0]                                        # state: label, no range, no window
        if l > 0:                                                        # first slot inside a cycle
            idx[l], idx[-1] = 1, 1                                       # one range and one window opened
        cost[tuple(idx)] = w[0] * (y[0] - v[l]) ** 2                     # cost of the first slot
    for t in range(1, n):                                                # forward pass, slot after slot
        new = np.full(dims, INF)                                         # costs at slot t
        choice = {}                                                      # previous label of each state
        for l2 in range(K + 1):                                          # label of slot t
            local = w[t] * (y[t] - v[l2]) ** 2                           # cost of slot t with this label
            for l1 in range(K + 1):                                      # label of slot t - 1
                src = cost[l1]                                           # costs of the states with label l1
                if l2 == l1 or l2 == 0:                                  # same label, or exit of a window
                    cand = src                                           # same counts of ranges and windows
                else:                                                    # new range of cycle l2
                    cand = np.full(src.shape, INF)                       # shifted copy of the costs
                    # Slices of the source and destination states
                    sl_src, sl_dst = [slice(None)] * (K + 1), [slice(None)] * (K + 1)
                    sl_src[l2 - 1], sl_dst[l2 - 1] = slice(0, P - 1), slice(1, P)  # one more range of l2
                    if l1 == 0:                                          # entry from outside: new window
                        sl_src[K], sl_dst[K] = slice(0, F - 1), slice(1, F)  # one more window
                    cand[tuple(sl_dst)] = src[tuple(sl_src)]             # costs moved to the new counts
                best = new[l2]                                           # best costs found so far for l2
                better = cand + local < best                             # states improved by l1
                if better.any():                                         # at least one improvement
                    best[better] = cand[better] + local                  # new best costs
                    new[l2] = best                                       # costs of l2 updated
                    choice.setdefault(l2, np.full(src.shape, -1))        # table of previous labels of l2
                    choice[l2][better] = l1                              # l1 recorded for those states
        back.append(choice)                                              # previous labels of slot t
        cost = new                                                       # slot t done
    i = np.unravel_index(np.argmin(cost), cost.shape)                    # best final state
    best_cost, state, labels = float(cost[i]), list(i), [int(i[0])]      # its cost, state and last label
    for t in range(n - 1, 0, -1):                                        # way back, from the last slot
        l2 = state[0]                                                    # label of slot t
        l1 = int(back[t - 1][l2][tuple(state[1:])])                      # label of slot t - 1
        prev = list(state[1:])                                           # counts before slot t
        if l2 != l1 and l2 != 0:                                         # slot t opened a range
            prev[l2 - 1] -= 1                                            # one range fewer
            if l1 == 0:                                                  # and a window
                prev[K] -= 1                                             # one window fewer
        state = [l1] + prev                                              # state of slot t - 1
        labels.append(l1)                                                # label of slot t - 1, in reverse order
    return best_cost, np.array(labels[::-1])                             # labels in the order of the slots


def optimal_staircase(y, w, max_windows, seed=0):
    """Labels of the best staircase of N_CYCLES levels: exact labelling and weighted mean levels in
    turn, from STAIRCASE_STARTS starting levels drawn among quantiles of the useful part of the profile."""
    K = config.N_CYCLES                                                  # levels of the staircase
    rng = np.random.default_rng(seed)                                    # fixed seed, repeatable starts
    high = y > config.USEFUL_SHARE * y.max()                             # slots above 2 % of the peak
    useful = y[high] if high.any() else y                                # useful part of the profile
    q = np.quantile(useful, np.linspace(0.05, 0.95, config.LEVEL_QUANTILES))   # candidate power levels, from quantiles
    best = (np.inf, None)                                                # best cost and labels so far
    for _ in range(config.STAIRCASE_STARTS):
        lev = np.sort(rng.choice(q, K, replace=False)).astype(float)     # random starting levels
        prev = np.inf                                                    # cost of the previous alternation
        for _ in range(config.STAIRCASE_ROUNDS):                         # alternations
            c, e = dp_staircase(y, lev, w, max_windows)                  # best labels for these levels
            for k in range(K):                                           # new level of each cycle
                if (e == k + 1).any():                                   # cycle present in the labels
                    lev[k] = np.average(y[e == k + 1], weights=w[e == k + 1])  # weighted mean of its slots
            if prev - c < 1e-9 * max(c, 1):                              # no more gain: end of this start
                break                                                    # end of the alternations
            prev = c                                                     # cost kept for the next comparison
        c, e = dp_staircase(y, lev, w, max_windows)                      # labels for the final levels
        if c < best[0]:                                                  # best start so far
            best = (c, e.copy())                                         # cost and labels of the best start
    return best[1]                                                       # labels of the best start


def renumber(e):
    """Labels 1..n in the order of the cycles present, without the empty cycles."""
    out = np.zeros_like(e)                                               # 0 outside the windows
    for n, k in enumerate([k for k in sorted(set(e.tolist())) if k > 0], start=1):  # cycles present
        out[e == k] = n                                                  # new number of cycle k
    return out                                                           # labels without gaps in the numbering


def three_cycles(e):
    """Geometry brought to N_CYCLES cycles: the second range of a two-range cycle as a new cycle, or
    else the second half of the longest range (if it lasts at least 30 minutes)."""
    e = e.copy()                                                         # labels left untouched outside
    while e.max() < config.N_CYCLES:                                     # too few cycles
        _, ranges = geometry(e)                                          # ranges of each cycle
        new = e.max() + 1                                                # number of the new cycle
        double = [k for k, p in enumerate(ranges, start=1) if len(p) == 2]  # cycles with two ranges
        if double:                                                       # second range of the first of them
            a, b = ranges[double[0] - 1][1]                              # start and end (min) of that range
        else:                                                            # longest range of all
            a, b = max((p for rg in ranges for p in rg), key=lambda p: p[1] - p[0])   # start and end (min)
            if b - a < config.MIN_SPLIT_MIN:                             # range too short to split
                break                                                    # cycles left unchanged
            a = (a + b) // 30 * 15                                       # middle of the range, on a slot border
        e[a // 15:b // 15] = new                                         # slots of the new cycle
    return e                                                             # labels with three cycles


def geometries(t, work):
    """Sub-step 2.1: every reading, weighting and number of windows, without duplicates."""
    X, running, noise = t["X"], t["running"], t["noise"]                 # retained days, running, noise
    share = float(running.mean())                                        # share of running days
    occ = share if share < config.FULL_USE else 1.0                      # occasional use (1 above 95 %)
    readings = [(X[running].mean(axis=0), occ)] if occ < 1 else []       # running days only, if some idle
    readings.append((X.mean(axis=0), 1.0))                               # mean of all the days, with weight 1
    weights = [np.ones(96), 1.0 / np.maximum(noise["sd_1h"], 1e-9) ** 2]  # plain, then inverse noise variance
    out, seen = [], set()                                                # geometries, and those already found
    for profile, o in readings:                                          # each reading of the target
        for w in weights:
            for f in config.N_WINDOWS:                                   # one, two or three windows
                e = three_cycles(renumber(optimal_staircase(profile, w / w.mean(), f)))  # labels of the staircase
                if ramp_rules_met(e) and (tuple(e), o) not in seen:      # new geometry under the rules
                    seen.add((tuple(e), o))                              # geometry recorded as found
                    out.append({"labels": [int(v) for v in e], "occasional_use": o})   # labels and occasional use
    (work / f"{t['name']}_geometries.json").write_text(json.dumps(out))  # writing of the geometries
    print(f"{t['name']}: {len(out)} geometries", flush=True)             # progress line of the target


# ---------------------------------------------------------------------------------------------
# 2.2 Candidates
# ---------------------------------------------------------------------------------------------
def unit_declaration(family, r, k):
    """RAMP declaration of a 1 W appliance switched on in cycle k only (k = 0, 1 or 2)."""
    L = r["func_cycle"]                                                  # minimum running time (min)
    lines = ["def declare(user):"] + appliance_text(family, 1, r, len(r["ranges"]))   # 1 W appliance
    for i, rg in enumerate(r["ranges"], start=1):                        # one specific cycle each
        on = float(i - 1 == k)                                           # 1 W in cycle k, 0 W in the others
        cw = ", ".join(f"cw{i}{j}={w}" for j, w in enumerate(rg, start=1))   # ranges of the cycle
        lines.append(f"    app.specific_cycle({i}, p_{i}1={on:g}, t_{i}1={L // 2}, p_{i}2={on:.1f}, "
                     f"t_{i}2={L - L // 2}, r_c{i}=0, {cw})")            # half of func_cycle on, half off
    return "\n".join(lines) + "\n"                                       # text of the declaration


def settings_of(e, L, share, var_w, continuous, occ):
    """RAMP settings of a geometry: windows and ranges in minutes, func_time from the window span."""
    windows, ranges = geometry(e)                                        # windows and ranges of the labels
    span = sum(b - a for a, b in windows)                                # total span of the windows (min)
    return {"labels": e, "windows": windows, "ranges": ranges, "func_cycle": L,
            "func_time": int(min(span, max(L, round(share * span)))), "random_var_w": var_w,
            "continuous": continuous, "occasional_use": occ}             # the settings of the candidate


def evaluate(t, r, cache):
    """Occupancy profile of each cycle (replica), levels by bounded least squares, and J."""
    key = (tuple(r["labels"]), r["func_cycle"], r["func_time"], r["random_var_w"], r["continuous"],
           r["occasional_use"])                                          # settings of a candidate, key of the cache
    if key not in cache:                                                 # candidate not evaluated yet
        # Occupancy profile of each cycle: mean of the runs of a 1 W appliance on in that cycle only,
        # the three cycles from one simulation (same switch-on events whatever the cycle on)
        B = replica.occupancy(unit_declaration(t["family"], r, 0), config.SEEDS["unit"], config.UNIT_RUNS)
        levels = lsq_linear(B, t["y"], bounds=(0, t["nameplate"])).x     # levels between 0 and the nameplate
        cache[key] = dict(r, B=B, levels=levels, J=objective(t, B @ levels))   # candidate and its J
    return cache[key]                                                    # same object for the same key


def candidates(t, work):
    """Sub-step 2.2: every order of the cycles of each geometry, then a grid of settings on the best
    orders; the N_KEPT best candidates on J."""
    modes = (1, 0) if t["family"] in config.DISCONTINUOUS_FAMILIES else (1,)   # discontinuous mode too
    cache, out = {}, []                                                  # cache of the evaluated candidates and list of results
    for g in json.loads((work / f"{t['name']}_geometries.json").read_text()):  # each geometry of 2.1
        e = np.array(g["labels"])                                        # labels of the 96 slots
        base = []                                                        # every order of the cycles
        for order in itertools.permutations(range(1, int(e.max()) + 1)):  # declaration order of the cycles
            e2 = np.zeros_like(e)                                        # labels in this order
            for rank, k in enumerate(order, start=1):                    # new number of each old cycle
                e2[e == k] = rank                                        # slots of cycle k under the new number
            s = settings_of(e2, config.BASE_FUNC_CYCLE, 1.0, 0.0, modes[0], g["occasional_use"])   # base settings
            base.append(evaluate(t, s, cache))                           # candidate of this order
        for c in sorted(base, key=lambda c: c["J"])[:config.ORDERS_KEPT]:   # the best orders
            for L, share, var_w, continuous in itertools.product(config.DURATIONS, config.WINDOW_SHARES,
                                                                 config.VARIABILITY, modes):  # each point of the grid
                s = settings_of(c["labels"], L, share, var_w, continuous, g["occasional_use"])
                if L <= sum(b - a for a, b in s["windows"]):             # func_cycle within the windows
                    out.append(evaluate(t, s, cache))                    # candidate of this point of the grid
        out += base
    # Each candidate once (one object per key of the cache, hence one entry per id(c)), ranked on J
    ranked = sorted({id(c): c for c in out}.values(), key=lambda c: c["J"])
    print(f"{t['name']}: {len(ranked)} candidates, J {ranked[0]['J']:.3f} to {ranked[-1]['J']:.3f}", flush=True)
    kept = [dict(c, labels=[int(v) for v in c["labels"]], B=c["B"].tolist(), levels=c["levels"].tolist())
            for c in ranked[:config.N_KEPT]]                             # best candidates, as plain lists
    (work / f"{t['name']}_candidates.json").write_text(json.dumps({"n_candidates": len(ranked), "candidates": kept}))


# ---------------------------------------------------------------------------------------------
# 2.3 Realisation at the nameplate power
# ---------------------------------------------------------------------------------------------
def nameplate_cycles(d, t1_high, period, p2):
    """t_i1, t_i2 and p_i2 of each cycle for the duty cycles d, with p_i1 = power = nameplate."""
    high = int(np.argmax(d))                                             # cycle of the highest duty cycle
    # Longest t1 of the cycles; at least d / (1 - d), for a t2 = t1 (1 - d) / d of 1 min or more
    t1_max = max(t1_high, int(np.ceil(d[high] / (1 - d[high]))))
    cycles = []                                                          # settings of each cycle
    for k, dk in enumerate(d):                                           # each cycle in turn
        t1 = t1_max if k == high else int(np.clip(round(dk * period), 1, t1_max))  # time at the nameplate
        t2 = int(np.clip(round(t1 * (1 - dk) / dk), 1, 1440))            # time t_i2 at p_i2
        cycles.append({"t1": t1, "t2": t2, "p2": p2, "d": float(dk)})    # settings of cycle k
    return cycles                                                        # settings of the cycles


def fixed_point(t, c, cycles, occupied, rounds, seed, t1_high, period, p2):
    """Correction of the duty cycles, up to a simulated mean of each zone equal to the target mean.

    occupied: occupied share of each zone (occupancy profiles of 2.2), or the occasional use (2.4)."""
    zones = [np.flatnonzero(np.array(c["labels"]) == k) for k in range(1, len(c["ranges"]) + 1)]  # slots per cycle
    target = np.array([t["y"][z].mean() for z in zones])                 # target mean of each zone
    d = np.array([cy["d"] for cy in cycles])                             # current duty cycles
    for it in range(rounds):                                             # iterations of the fixed point
        sim = replica.simulate(declaration(t, c, cycles), seed + it, config.FIXED_POINT_RUNS).mean(axis=0)
        obs = np.array([sim[z].mean() for z in zones])                   # simulated mean of each zone
        # Correction ratio of each zone, p_i2 removed, within its bounds
        ratio = np.clip((target - p2 * occupied) / np.maximum(obs - p2 * occupied, 1e-6), *config.RATIO_BOUNDS)
        d = np.clip(d * ratio, *config.DUTY_BOUNDS)                      # corrected duty cycles
        cycles = nameplate_cycles(d, t1_high, period, p2)                # cycles of the new duty cycles
    return cycles                                                        # cycles after the last iteration


def nameplate(t, work):
    """Sub-step 2.3: each candidate at the nameplate, for the long and the short period of the cycles."""
    X, running, n = t["X"], t["running"], t["nameplate"]                 # days, running flags, nameplate
    measured = t["p_i2_measured"]                                        # p_i2 measured at step 1.4
    median_peak = float(np.median((X[running] if running.any() else X).max(axis=1)))  # median daily peak of the running days
    realised = []                                                        # realised candidates
    for rank, c in enumerate(json.loads((work / f"{t['name']}_candidates.json").read_text())["candidates"], start=1):
        long_period = config.LONG_PERIOD[c["continuous"]]                # long period of the cycles (min)
        for period in (long_period, config.SHORT_PERIOD):            # the two periods in competition
            levels = np.array(c["levels"])                               # levels of 2.2
            p2 = float(min(measured, config.P_I2_CAP * max(levels.min(), 0.0)))   # p_i2: the measured value, capped
            d = np.clip((levels - p2) / (n - p2), *config.DUTY_BOUNDS)   # share of time at the nameplate
            t1_high = int(np.clip(round(15 * (median_peak - p2) / (n - p2)), 1, 15))  # t1 of the highest cycle
            zones = [np.flatnonzero(np.array(c["labels"]) == k) for k in range(1, len(c["ranges"]) + 1)]
            occupied = np.array([np.array(c["B"]).sum(axis=1)[z].mean() for z in zones])  # occupied share per zone
            cycles = fixed_point(t, c, nameplate_cycles(d, t1_high, period, p2), occupied,
                                 config.FIXED_POINT_ROUNDS[0], config.SEEDS["fixed_23"], t1_high, period, p2)
            kept = {k: v for k, v in c.items() if k != "B"}              # occupancy profiles no longer needed
            realised.append(kept | {"candidate_rank": rank, "cycles": cycles, "t1_high": t1_high,
                                    "cycle_period": period, "p2": p2})   # candidate with its cycles
            print(f"{t['name']}: candidate {rank}, period {period} min realised", flush=True)
    (work / f"{t['name']}_realised.json").write_text(
        json.dumps({"median_running_peak": median_peak, "realised": realised}))   # realised candidates


# ---------------------------------------------------------------------------------------------
# 2.4 Borders and arbitration
# ---------------------------------------------------------------------------------------------
def shift_borders(t, c):
    """Moves of one slot of every border, kept when J drops, then two iterations of the fixed point."""
    seed, runs = config.SEEDS["borders"], config.BORDER_RUNS             # same seeds for every trial
    J = objective(t, replica.simulate(declaration(t, c, c["cycles"]), seed, runs).mean(axis=0))
    for _ in range(config.BORDER_PASSES):                                # passes over the borders
        gain = False                                                     # no move kept yet in this pass
        e = np.array(c["labels"])                                        # labels at the start of the pass
        for i in [i for i in range(1, 96) if e[i] != e[i - 1]]:          # each border of the list
            for left in (True, False):                                   # move to the left, then to the right
                e2 = np.array(c["labels"])                               # labels of the current candidate
                if left:                                                 # move to the left
                    e2[i] = e2[i - 1]                                    # slot i given to the left run
                else:
                    e2[i - 1] = e2[i]                                    # slot i - 1 given to the right run
                windows, ranges = geometry(e2)                           # geometry after the move
                if set(e2.tolist()) != set(c["labels"]) or not ramp_rules_met(e2):   # vanished cycle or broken rule
                    continue                                             # move refused
                # Candidate with the moved border; func_time at most the new span of the windows
                c2 = dict(c, labels=[int(v) for v in e2], windows=windows, ranges=ranges,
                          func_time=int(min(sum(b - a for a, b in windows), c["func_time"])))
                J2 = objective(t, replica.simulate(declaration(t, c2, c["cycles"]), seed, runs).mean(axis=0))
                if J2 < J - config.BORDER_GAIN:                          # clear drop of J: move kept
                    c, J, gain = c2, J2, True                            # pass continued on the next border
                    break                                                # other direction of this border skipped
        if not gain:                                                     # no move kept: end of the passes
            break                                                        # end of the search
    cycles = fixed_point(t, c, c["cycles"], c["occasional_use"], config.FIXED_POINT_ROUNDS[1],
                         config.SEEDS["fixed_24"], c["t1_high"], c["cycle_period"], c["p2"])  # fixed point again
    return dict(c, cycles=cycles)                                        # candidate with its new cycles


def borders(t, work):
    """Sub-step 2.4: border shifts of every realised candidate, then arbitration on new seeds."""
    finalists = []                                                       # one finalist per realised candidate
    for c in json.loads((work / f"{t['name']}_realised.json").read_text())["realised"]:  # each candidate of 2.3
        c = shift_borders(t, c)                                          # candidate after the shifts
        c["ramp_text"] = declaration(t, c, c["cycles"])
        sim = replica.simulate(c["ramp_text"], config.SEEDS["arbitration"], config.CHECK_RUNS).mean(axis=0)
        c["J_arbitration"] = objective(t, sim)                           # J on new seeds
        finalists.append(c)
        print(f"{t['name']}: finalist {c['candidate_rank']}, period {c['cycle_period']} min, "
              f"J {c['J_arbitration']:.3f}", flush=True)
    choice = min(finalists, key=lambda c: c["J_arbitration"])            # lowest J on the new seeds
    (work / f"{t['name']}_choice.json").write_text(json.dumps(choice))   # chosen finalist, for 2.5


# ---------------------------------------------------------------------------------------------
# 2.5 Check with two seeds and the six criteria
# ---------------------------------------------------------------------------------------------
def result_file(t, c, days_sim, m1, m2, extra):
    """Content of the result file of a model: parameters entered in RAMP, six criteria with each seed,
    thresholds of the note J, sampling error and two measures of realism of the simulated days."""
    X, row = t["X"], t["row"]                                            # retained days and row of the target
    peaks_m, peaks_s = X.max(axis=1), days_sim.max(axis=1)               # daily peaks, measured and simulated
    return {"client": row.client, "target": row.target, "name": t["name"], "family": row.family,
            "period": row.period, "fleet": "" if pd.isna(row.fleet) else row.fleet, "season": row.season,
            "season_year": int(row.season_year), "nameplate_W": t["nameplate"], "nameplate_source": t["nameplate_source"],
            "windows": c["windows"], "func_time": c["func_time"], "func_cycle": c["func_cycle"],
            "occasional_use": round(c["occasional_use"], 3), "random_var_w": c["random_var_w"],
            "continuous": c["continuous"],
            "cycles": [{"p1": t["nameplate"], "p2": round(cy["p2"], 1), "t1": cy["t1"], "t2": cy["t2"],
                        "duty_cycle": round(cy["d"], 4), "ranges": rg} for cy, rg in zip(c["cycles"], c["ranges"])],
            "p_i2_measured_W": t["p_i2_measured"], "p_i2_W": round(c["p2"], 2), "t1_high": c["t1_high"],
            "cycle_period": c["cycle_period"], "retained_days": len(X), "running_days": int(row.running_days),
            "running_share": round(float(t["running"].mean()), 3),
            "criteria_seed_1": m1, "criteria_seed_2": m2, "thresholds": t["limits"],
            "chance": {k: float(row[f"q_{k}"]) for k in config.CRITERIA},
            "realism": {"daily_peak_P95_simulated_over_measured":
                        float(np.percentile(peaks_s, 95) / max(np.percentile(peaks_m, 95), 1e-9)),
                        "share_simulated_slots_above_measured_max": float(np.mean(days_sim > X.max()))},
            "J_arbitration": c["J_arbitration"], "labels": c["labels"], **extra}


def check(t, work, out):
    """Sub-step 2.5: simulation with the two check seeds, six criteria and result files."""
    name = t["name"]                                                     # name of the target
    steps = {k: json.loads((work / f"{name}_{k}.json").read_text())      # files of 2.1 to 2.4
             for k in ("geometries", "candidates", "realised", "choice")}
    c = steps["choice"]                                                  # chosen finalist
    days_sim = common.simulate(c["ramp_text"], config.CHECK_SEEDS[0], config.CHECK_RUNS)   # first check, simulated by RAMP itself
    profile = days_sim.mean(axis=0)                                      # simulated mean profile, first seed
    second = common.simulate(c["ramp_text"], config.CHECK_SEEDS[1], config.CHECK_RUNS).mean(axis=0)   # second check, with the other seed
    m1, m2 = common.criteria(t["y"], profile), common.criteria(t["y"], second)   # six criteria with each seed
    # Largest gap between the days of the replica and of RAMP for the first check (0 when they agree)
    gap = float(np.abs(replica.simulate(c["ramp_text"], config.CHECK_SEEDS[0], config.CHECK_RUNS) - days_sim).max())
    extra = {"median_running_peak_W": round(steps["realised"]["median_running_peak"], 1),
             "n_geometries": len(steps["geometries"]), "n_candidates": steps["candidates"]["n_candidates"],
             "penalty_weight": config.PENALTY_WEIGHT, "replica_gap_W": gap}
    p = result_file(t, c, days_sim, m1, m2, extra)                       # content of the result file
    np.save(out / f"{name}_profile.npy", profile)                        # simulated mean profile, first seed
    np.save(out / f"{name}_profile_seed2.npy", second)                   # simulated mean profile, second seed
    (out / "ramp_inputs" / f"{name}.py").write_text(c["ramp_text"])
    (out / f"{name}.json").write_text(json.dumps(p, indent=1, ensure_ascii=False))
    print(f"{name}: NRMSE {m1['NRMSE']:.3f} / {m2['NRMSE']:.3f}, "
          f"replica gap {gap:.1e} W", flush=True)


# ---------------------------------------------------------------------------------------------
# Order of the sub-steps
# ---------------------------------------------------------------------------------------------
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("target", help="name of the target, for instance 0043SAM__2025-03")
    parser.add_argument("--out", default=str(config.CALIBRATION), help="output folder (default results/calibration)")
    parser.add_argument("--targets", default=str(config.TARGETS), help="folder of step 1 (default results/targets)")
    parser.add_argument("--penalty-weight", type=float, default=config.PENALTY_WEIGHT,
                        help="weight of the four penalties of J (0 for the note J without them)")
    parser.add_argument("--parts", default="1,2,3,4,5", help="sub-steps to run, among 1,2,3,4,5")
    args = parser.parse_args()                                           # reading of the options
    config.PENALTY_WEIGHT = args.penalty_weight                          # weight of the penalties for this run
    out = Path(args.out)
    work = out / "steps"                                                 # folder of the intermediate files
    for folder in (work, out / "ramp_inputs"):
        folder.mkdir(parents=True, exist_ok=True)
    T = target_data(Path(args.targets), args.target)
    parts = args.parts.split(",")
    if "1" in parts:                                                     # 2.1 geometries
        geometries(T, work)
    if "2" in parts:                                                     # 2.2 candidates
        candidates(T, work)
    if "3" in parts:                                                     # 2.3 nameplate
        nameplate(T, work)
    if "4" in parts:                                                     # 2.4 borders and arbitration
        borders(T, work)
    if "5" in parts:                                                     # 2.5 check with two seeds
        check(T, work, out)
