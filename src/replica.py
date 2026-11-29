"""Exact and fast replica of the RAMP engine for the declarations written by step 2.

The engine (ramp/core/core.py, continuous mode) draws its random numbers from the random module of
Python, in a fixed order: per day, the occasional use, the borders of the three windows, the daily time
of use, the duty cycles, then for each switch-on event its start and its length. The replica makes the
same draws, in the same order, from the same seed (the Mersenne Twister of Python, rewritten below), with
the same rules, so it gives the same simulated days as the engine, value for value (checked by step 2 on
every model). It is compiled by numba, and it leaves out the parts of the engine that these declarations
do not use (several users or appliances, coincident switch-on, day types, flat use).
The engine itself is not used here and is unchanged."""
import random                                      # starting state of the random stream of a seed
import numpy as np                                 # numerical arrays and calculations
from numba import njit                             # compilation of the loops
import config                                      # settings of the method


# ---------------------------------------------------------------------------------------------
# Reading of a declaration
# ---------------------------------------------------------------------------------------------
class Appliance:
    """Stand-in of a RAMP appliance: records the settings given by the declaration."""

    def __init__(self, **settings):
        self.settings, self.window_settings, self.cycle_settings = settings, {}, {}   # settings of the appliance, as declared

    def windows(self, **settings):
        self.window_settings = settings                                  # windows and random_var_w

    def specific_cycle(self, number, **settings):
        self.cycle_settings.update(settings)                             # p_11, t_11, cw11, ... of every cycle


class User:
    """Stand-in of a RAMP user: keeps the appliance of the declaration."""

    def add_appliance(self, **settings):
        self.appliance = Appliance(**settings)                           # the one appliance of the file
        return self.appliance


def read(text):
    """Settings of the appliance of a declaration (Python text that defines declare(user)), as arrays."""
    space, user = {}, User()                                             # namespace and stand-in user
    exec(text, space)                                                    # definition of the function declare(user) of the text
    space["declare"](user)                                               # declaration run on the stand-in
    a, w, c = user.appliance.settings, user.appliance.window_settings, user.appliance.cycle_settings
    windows = np.array([w.get(f"window_{i}", [0, 0]) for i in (1, 2, 3)], dtype=np.int64)   # [0, 0] if absent
    return {"func_time": int(a["func_time"]), "func_cycle": int(a["func_cycle"]),
            "n_cycles": int(a["fixed_cycle"]), "continuous": int(a["continuous_duty_cycle"]),
            "occasional_use": float(a["occasional_use"]), "p_var": float(a["thermal_p_var"]),
            "t_var": float(a["time_fraction_random_variability"]), "windows": windows,
            "var": np.array([int(w.get("random_var_w", 0) * (y - x)) for x, y in windows], dtype=np.int64),
            "p1": np.array([c.get(f"p_{k}1", 0) for k in (1, 2, 3)], dtype=float),
            "t1": np.array([int(c.get(f"t_{k}1", 0)) for k in (1, 2, 3)], dtype=np.int64),
            "p2": np.array([c.get(f"p_{k}2", 0) for k in (1, 2, 3)], dtype=float),
            "t2": np.array([int(c.get(f"t_{k}2", 0)) for k in (1, 2, 3)], dtype=np.int64),
            "r": np.array([c.get(f"r_c{k}", 0) for k in (1, 2, 3)], dtype=float),
            "cw": np.array([[c.get(f"cw{k}{j}", [0, 0]) for j in (1, 2)] for k in (1, 2, 3)], dtype=np.int64)}


# ---------------------------------------------------------------------------------------------
# Random numbers of Python (module random), rewritten for numba: same numbers for the same seed
# ---------------------------------------------------------------------------------------------
@njit(cache=True)
def word(mt, pos):
    """Next 32-bit number of the Mersenne Twister of Python; mt: its 624 numbers, pos[0]: place in mt."""
    if pos[0] >= 624:                                                    # every number used: new set of 624
        for k in range(624):
            y = (mt[k] & 0x80000000) | (mt[(k + 1) % 624] & 0x7fffffff)
            mt[k] = mt[(k + 397) % 624] ^ (y >> 1) ^ (0x9908b0df if y & 1 else 0)
        pos[0] = 0
    y = mt[pos[0]]                                                       # number of this place
    pos[0] += 1
    y ^= y >> 11                                                         # tempering, as in Python
    y ^= (y << 7) & 0x9d2c5680
    y ^= (y << 15) & 0xefc60000
    return y ^ (y >> 18)


@njit(cache=True)
def unit(mt, pos):
    """random.random(): a number in [0, 1) made of two 32-bit numbers."""
    a, b = word(mt, pos) >> 5, word(mt, pos) >> 6
    return (a * 67108864.0 + b) * (1.0 / 9007199254740992.0)


@njit(cache=True)
def uniform(mt, pos, a, b):
    """random.uniform(a, b)."""
    return a + (b - a) * unit(mt, pos)


@njit(cache=True)
def below(mt, pos, n):
    """random._randbelow(n): a whole number in [0, n), drawn again while too large."""
    k, m = 0, n                                                          # number of bits of n
    while m > 0:
        k, m = k + 1, m >> 1
    r = word(mt, pos) >> (32 - k)
    while r >= n:
        r = word(mt, pos) >> (32 - k)
    return r


@njit(cache=True)
def randint(mt, pos, a, b):
    """random.randint(a, b), both ends included."""
    return a + below(mt, pos, b - a + 1)


# ---------------------------------------------------------------------------------------------
# Draws of one day, in the order of the engine
# ---------------------------------------------------------------------------------------------
@njit(cache=True)
def duty(mt, pos, var, t1, p1, t2, p2, row):
    """Values of one duty cycle written in row (engine: duty_cycle): p1 during about t1 minutes, then p2
    during about t2 minutes. Return the length of the cycle."""
    n1 = int(t1 * uniform(mt, pos, 1 + var, 1 - var))                   # minutes at the power p1 in this cycle
    n2 = int(t2 * uniform(mt, pos, 1 + var, 1 - var))                    # minutes at the power p2 in this cycle
    row[:n1] = p1
    row[n1:n1 + n2] = p2
    return n1 + n2


@njit(cache=True)
def day_cycles(mt, pos, n, pv, p1, t1, p2, t2, r, vals, lens):
    """Duty cycles of the day (engine: assign_random_cycles), in vals and lens; with three cycles, each
    one is drawn in its normal or its reversed order."""
    q1, q2 = np.zeros(3), np.zeros(3)                                    # powers of the day
    q1[0], q2[0] = p1[0] * uniform(mt, pos, 1 - pv, 1 + pv), p2[0] * uniform(mt, pos, 1 - pv, 1 + pv)
    lens[0] = duty(mt, pos, r[0], t1[0], q1[0], t2[0], q2[0], vals[0])  # duty cycle 1, drawn as in the engine
    if n >= 2:
        q1[1], q2[1] = p1[1] * uniform(mt, pos, 1 - pv, 1 + pv), p2[1] * uniform(mt, pos, 1 - pv, 1 + pv)
        lens[1] = duty(mt, pos, r[1], t1[1], q1[1], t2[1], q2[1], vals[1])   # duty cycle 2, drawn as in the engine
    if n >= 3:
        q1[2], q2[2] = p1[2] * uniform(mt, pos, 1 - pv, 1 + pv), p2[2] * uniform(mt, pos, 1 - pv, 1 + pv)
        other = np.zeros(vals.shape[1])                                  # reversed cycle
        for k in range(3):                                               # normal or reversed, at random
            m = duty(mt, pos, r[k], t1[k], q1[k], t2[k], q2[k], vals[k])
            m2 = duty(mt, pos, r[k], t2[k], q2[k], t1[k], q1[k], other)
            if below(mt, pos, 2) == 1:                                   # random.choice of the two
                vals[k, :m2] = other[:m2]
                m = m2
            lens[k] = m
    else:                                                                # undeclared cycles: cycle 1
        for k in range(n, 3):
            vals[k, :lens[0]] = vals[0, :lens[0]]
            lens[k] = lens[0]


@njit(cache=True)
def cycle_of(cw, n, low, high):
    """Cycle (1 to 3) of an event, or 0 (engine: rand_switch_on_window): for an event over midnight, the
    first declared cycle whose range holds its start; otherwise the first cycle whose range it touches."""
    if high < low:                                                       # switch-on event that crosses midnight
        for k in range(n):
            for j in range(2):
                if cw[k, j, 1] > cw[k, j, 0] and cw[k, j, 0] <= low < cw[k, j, 1]:
                    return k + 1
        return 0
    for k in range(3):                                                   # undeclared ranges are [0, 0]
        for j in range(2):
            if not ((low < cw[k, j, 0] and high < cw[k, j, 0]) or (low > cw[k, j, 1] and high > cw[k, j, 1])):
                return k + 1
    return 0


@njit(cache=True)
def switch_on(mt, pos, sa, sb, ns, L, rand_time, n, cw, continuous, lens):
    """One switch-on event (engine: rand_switch_on_window): start drawn among the free minutes that leave
    L minutes, in the order of the list of free runs; length drawn between L and the time of use within the
    first free run that holds the start; cycle by the rules of the engine, drawn again up to 200 times if
    none; without a continuous duty cycle, at most one cycle long. Return (start, length, cycle), start -1
    if none."""
    for _ in range(201):
        total = 0                                                        # count of the possible starting minutes
        for i in range(ns):
            if sb[i] - sa[i] >= L:
                total += sb[i] - sa[i] - L + 1
        if total == 0:
            return -1, 0, 0
        k = below(mt, pos, total)                                        # random.randint(0, total - 1)
        start = 0
        for i in range(ns):                                              # start of rank k
            if sb[i] - sa[i] >= L:
                if k < sb[i] - sa[i] - L + 1:
                    start = sa[i] + k
                    break
                k -= sb[i] - sa[i] - L + 1
        j = 0                                                            # first free run that holds it
        while not (sa[j] <= start <= sb[j] - L):
            j += 1
        largest = min(rand_time, sb[j] - start)                          # longest possible switch-on event
        length = int(uniform(mt, pos, L, largest)) if largest > L else L
        cycle = cycle_of(cw, n, start % 1440, (start + length - 1) % 1440)
        if cycle > 0:
            if continuous == 0 and length > lens[cycle - 1]:             # at most one cycle long
                length = lens[cycle - 1]
            return start, length, cycle
    return -1, 0, 0


@njit(cache=True)
def timeline(mt, pos, n_days, func_time, L, n, continuous, occ, pv, tv, windows, var, p1, t1, p2, t2, r, cw,
             max_len):
    """Power and cycle of every minute of the timeline of the engine (engine:
    generate_continuous_load_profile, one appliance, one user)."""
    power, label = np.zeros(n_days * 1440), np.zeros(n_days * 1440, dtype=np.int8)
    if func_time == 0:                                                   # appliance with no time of use
        return power, label
    sa, sb = np.zeros(8192, dtype=np.int64), np.zeros(8192, dtype=np.int64)   # free runs [sa, sb) of a day
    ws = np.zeros((3, 2), dtype=np.int64)                                # windows of a day
    vals, lens = np.zeros((3, max_len)), np.zeros(3, dtype=np.int64)    # duty cycles of a day
    for day in range(n_days):
        if uniform(mt, pos, 0, 1) > occ:                                 # day without use, drawn from occasional_use
            continue
        off = day * 1440                                                 # first minute of the day
        for i in range(3):                                               # windows moved at random
            a = randint(mt, pos, windows[i, 0] - var[i], windows[i, 0] + var[i])
            b = randint(mt, pos, windows[i, 1] - var[i], windows[i, 1] + var[i])
            ws[i, 0] = 0 if windows[i, 0] == 0 else max(a, 0)            # within the day, day borders kept
            ws[i, 1] = 1440 if windows[i, 1] == 1440 else min(b, 1440)
        end, begin = -1, -1                                              # windows at midnight
        for i in range(3):
            if ws[i, 0] != ws[i, 1]:
                if ws[i, 1] >= 1438:
                    end = i
                if ws[i, 0] <= 2:
                    begin = i
        if end >= 0 and begin >= 0 and end != begin:                     # one window over midnight
            ws[end, 1] = 1440 + ws[begin, 1]
            ws[begin, 0], ws[begin, 1] = 0, 0
        factor = uniform(mt, pos, 1 - tv, 1 + tv)                        # time of use of the day
        rand_time = max(int(np.rint(uniform(mt, pos, func_time, int(func_time * factor)))), L)
        span = ws[0, 1] - ws[0, 0] + ws[1, 1] - ws[1, 0] + ws[2, 1] - ws[2, 0]
        if rand_time > 0.99 * span:
            rand_time = int(0.99 * span)
        rand_time = max(rand_time, L)
        ns = 0                                                           # free runs of the day
        for i in range(3):
            if ws[i, 0] != ws[i, 1]:
                a2 = max(0, ws[i, 0] + off)
                b2 = min(ws[i, 1] + off + (L if ws[i, 1] >= 1438 else 0), n_days * 1440)
                if a2 < b2:
                    sa[ns], sb[ns] = a2, b2
                    ns += 1
        if ns == 0:
            continue
        day_cycles(mt, pos, n, pv, p1, t1, p2, t2, r, vals, lens)       # duty cycles of the day
        used = 0
        while used <= rand_time and rand_time != 0:                      # events until the time is spent
            start, length, cycle = switch_on(mt, pos, sa, sb, ns, L, rand_time, n, cw, continuous, lens)
            if start < 0:
                break
            used += length
            if used > rand_time:                                         # last event cut to the time left
                length -= used - rand_time
                if length <= 0:
                    break
            for j in range(length):                                      # cycle repeated over the event
                power[start + j] = vals[cycle - 1, j % lens[cycle - 1]]
                label[start + j] = cycle
            last = start + length - 1                                    # free run of the event, split as
            for i in range(ns):                                          # the engine does (empty runs kept)
                if start >= sa[i] and last <= sb[i]:
                    a, b = sa[i], sb[i]
                    if start == a and last == b:                         # whole free run used
                        sa[i:ns - 1], sb[i:ns - 1] = sa[i + 1:ns].copy(), sb[i + 1:ns].copy()
                        ns -= 1
                    elif start == a:                                     # right part of the free run left
                        sa[i] = last + 1
                    elif last == b:                                      # left part of the free run left
                        sb[i] = start
                    else:                                                # both parts of the free run left
                        sa[i + 2:ns + 1], sb[i + 2:ns + 1] = sa[i + 1:ns].copy(), sb[i + 1:ns].copy()
                        sb[i] = start
                        sa[i + 1], sb[i + 1] = last + 1, b
                        ns += 1
                    break
    return power, label


# ---------------------------------------------------------------------------------------------
# Runs
# ---------------------------------------------------------------------------------------------
def run(d, seed):
    """Power and cycle of every minute of one run (padding day, SIM_DAYS + 1 days, padding day), as the
    engine gives them after random.seed(seed)."""
    state = random.Random(seed).getstate()[1]                            # 624 numbers and the place
    mt, pos = np.array(state[:624], dtype=np.int64), np.array([state[624]], dtype=np.int64)
    max_len = int(np.max((d["t1"] + d["t2"]) * (1 + np.abs(d["r"])))) + 2   # longest possible duty cycle (minutes)
    return timeline(mt, pos, config.SIM_DAYS + 3, d["func_time"], d["func_cycle"], d["n_cycles"],
                    d["continuous"], d["occasional_use"], d["p_var"], d["t_var"], d["windows"], d["var"],
                    d["p1"], d["t1"], d["p2"], d["t2"], d["r"], d["cw"], max_len)


def days(minutes):
    """Days kept by common.simulate: 15-minute means of the real days, the first real day dropped."""
    n_days = config.SIM_DAYS + 3                                         # days of the timeline
    return minutes.reshape(n_days, 96, 15).mean(axis=2)[2:n_days - 1]    # SIM_DAYS days


def simulate(text, seed, runs):
    """Same output as common.simulate(text, seed, runs): runs x SIM_DAYS simulated days of 96 slots."""
    d = read(text)                                                       # settings of the declaration
    return np.concatenate([days(run(d, seed + g)[0]) for g in range(runs)])


def occupancy(text, seed, runs):
    """Mean occupancy of each cycle (96 x number of cycles) for the 1 W declaration of step 2.2, in one
    simulation: the draws of the engine do not depend on which cycle is on, so the cycle of each minute
    gives at once the profiles of the declarations with cycle 1, 2 or 3 on."""
    d = read(text)                                                       # settings of the declaration
    labels = [run(d, seed + g)[1] for g in range(runs)]                  # cycle of every minute, each run
    return np.column_stack([np.concatenate([days((x == k).astype(float)) for x in labels]).mean(axis=0)
                            for k in range(1, d["n_cycles"] + 1)])
