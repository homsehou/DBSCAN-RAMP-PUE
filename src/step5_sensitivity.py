"""Step 5: justification of the method on the data of this version.

Length of the bootstrap blocks with days that keep their order (5.2), sampling error against the number of
running days (5.4) and settings without a published value (5.5).
A known truth is the mean day of a season-year of at least TEST_POPULATION_DAYS retained days; months of
consecutive days are drawn from it.
Run: python src/step5_sensitivity.py [--workers 14]"""
import config                                      # settings of the method (first, before numpy)
import argparse                                    # reading of the command-line options
import shutil                                      # copy of whole folders
import subprocess                                  # run of step 1 for the variants
import sys                                         # path of the Python interpreter
import zlib                                        # number computed from a text, for the seed of a test
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor   # several tests at the same time
from pathlib import Path                           # paths of files and folders
import numpy as np                                 # numerical arrays and calculations
import pandas as pd                                # tables of data (DataFrame)
import common                                      # tools shared by the steps
import step1_data as step1                         # thresholds and bootstrap of step 1.3
from step3_analysis import season_days             # retained days of each season-year

HERE = Path(__file__).resolve().parent             # folder src/
OUT = config.SENSITIVITY                           # folder of this step


def rng_of(text):
    """Random generator with a seed made of the test seed and a number computed from a text."""
    return np.random.default_rng([config.TEST_SEED, zlib.crc32(text.encode())])


def populations():
    """Known truths: season-years of at least TEST_POPULATION_DAYS retained days, with the pool of days of
    their appliance (the pool sets the threshold of the FFT, as in step 1.3)."""
    targets = common.target_table()                                      # targets of step 1
    calibrated = targets[targets.status == "to calibrate"]
    fleets = calibrated.groupby("client").fleet.first().fillna("")       # fleet of the calibrated targets of each client
    out = []                                                             # one item per known truth
    for key, (_, _, X) in season_days(targets).items():
        if len(X) >= config.TEST_POPULATION_DAYS:                        # long enough to be a known truth
            name = f"{key[0]} {key[2]} {key[3]}"                         # client, season and year
            out.append((name, X, step1.pool_of(config.TARGETS, key[0], fleets[key[0]])))
    return out


# ---------------------------------------------------------------------------------------------
# 5.2 Test with a known truth
# ---------------------------------------------------------------------------------------------
def series_month(P, n, rng):
    """Days of a month of n days made of series of consecutive days (mean length SERIES_MEAN_DAYS)."""
    idx = []                                                             # days of the month, in series
    while len(idx) < n:
        start, length = rng.integers(0, len(P)), rng.geometric(1 / config.SERIES_MEAN_DAYS)
        idx += [(start + i) % len(P) for i in range(length)]             # one series of consecutive days
    return P[idx[:n]]


def known_truth(item):
    """5.2 for one known truth: coverage of the 95th percentile of the NRMSE with months made of series of
    consecutive days."""
    name, P, _ = item                                                    # truth and its days
    mu, rng = P.mean(axis=0), rng_of(name)                               # truth and generator
    blocks = []                                                          # rows of the test
    for n in config.TEST_MONTH_DAYS:                                     # months of 22 and 11 days
        for _ in range(config.TEST_MONTHS):
            S = series_month(P, n, rng)                                  # month of consecutive days
            if S.mean(axis=0).max() <= 0:                                # month without consumption
                continue                                                 # not tested
            gap = common.criteria(S.mean(axis=0), mu)["NRMSE"]           # NRMSE of the truth against the month
            row = {"truth": name, "days": n}                             # one row per month
            for b in (1, 3, 7):                                          # block lengths compared
                B = step1.draw_means(S, step1.circular_draws(n, rng, config.BOOTSTRAP_DRAWS, block=b))   # bootstrap means
                q = np.percentile(common.criteria_rows(np.broadcast_to(S.mean(axis=0), B.shape), B)["NRMSE"], 95)
                row[f"covered_blocks_{b}"] = gap <= q                    # truth within the 95th percentile
            blocks.append(row)                                           # result of the month
    return blocks


def known_truth_tests(workers):
    """Sub-step 5.2 over every known truth, several at a time."""
    items = populations()
    print(f"known truths: {len(items)}", flush=True)
    Bk = []                                                              # rows of the test
    with ProcessPoolExecutor(workers) as pool:                           # one truth per processor
        for b in pool.map(known_truth, items):                           # results truth by truth
            Bk += b
    t = pd.DataFrame(Bk)                                                 # table of the months
    t.to_csv(OUT / "block_check.csv", index=False)                       # writing of the table
    print(t.groupby("days")[[c for c in t if c.startswith("covered")]].mean().round(3).to_string())


# ---------------------------------------------------------------------------------------------
# 5.4 Sampling error against the number of running days
# ---------------------------------------------------------------------------------------------
def chance_by_days():
    """Sub-step 5.4: sampling error of the NRMSE of the targets by number of running days."""
    t = common.target_table()                                            # targets of step 1
    c = t[t.status == "to calibrate"].copy()
    c["running_days_bin"] = pd.cut(c.running_days, [9, 14, 19, 24, 31])  # classes of running days
    table = c.groupby("running_days_bin", observed=True).q_NRMSE.agg(["size", "mean", "median", "max"]).reset_index()
    table.to_csv(OUT / "chance_by_running_days.csv", index=False)        # writing of the table
    print(table.to_string(index=False))                                  # table printed on the screen


# ---------------------------------------------------------------------------------------------
# 5.5 Settings without a published value
# ---------------------------------------------------------------------------------------------
def build(item):
    """Targets of one variant: steps 1.2 and 1.3 with its settings, on the clean days of step 1.1."""
    name, setting = item                                                 # name and settings of the variant
    folder = OUT / name                                                  # folder of the variant
    shutil.copytree(config.TARGETS / "days", folder / "days", dirs_exist_ok=True)   # clean days of 1.1
    options = [o for k, v in setting.items() for o in ("--set", f"{k}={v}")]   # settings of the variant
    subprocess.run([sys.executable, str(HERE / "step1_data.py"), "--parts", "2,3", "--out", str(folder), *options],
                   check=True, capture_output=True)                     # steps 1.2 and 1.3
    return name


def judge_variants():
    """Sub-step 5.5: each variant against the base targets: targets lost, targets moved beyond their sampling
    error and new targets."""
    base = common.target_table()
    base = base[base.status == "to calibrate"]
    rows = []                                                            # one row per variant
    for name in config.VARIANTS:
        v = common.target_table(OUT / name)                              # targets of the variant
        lost = gaps = 0                                                  # counters of the variant
        for target, r in base.iterrows():
            if target not in v.index or v.loc[target, "status"] != "to calibrate":   # target lost by the variant
                lost += 1
                continue
            yb = np.load(config.TARGETS / "noise" / f"{target}.npz")["target"]   # mean day of the base target
            yv = np.load(OUT / name / "noise" / f"{target}.npz")["target"]   # mean day of the variant target
            gaps += common.criteria(yb, yv)["NRMSE"] > r.q_NRMSE         # target moved beyond its sampling error
        rows.append({"variant": name, "targets": len(base), "lost": lost, "moved_beyond_chance": gaps,
                     "new_targets": int((v.status == "to calibrate").sum() - (len(base) - lost))})
    t = pd.DataFrame(rows)                                               # table of the variants
    t.to_csv(OUT / "variants.csv", index=False)                          # writing of the table
    print(t.to_string(index=False))                                      # table printed on the screen


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--workers", type=int, default=4, help="tests run at the same time")
    parser.add_argument("--parts", default="2,4,5", help="sub-steps: 2, 4, 5")
    args = parser.parse_args()                                           # reading of the options
    OUT.mkdir(parents=True, exist_ok=True)                               # folder of this step
    parts = args.parts.split(",")
    if "2" in parts:                                                     # 5.2, length of the bootstrap blocks
        known_truth_tests(args.workers)
    if "4" in parts:                                                     # 5.4, sampling error against the running days
        chance_by_days()
    if "5" in parts:                                                     # 5.5, settings without a published value
        with ThreadPoolExecutor(args.workers) as pool:                   # variants built at the same time
            for name in pool.map(build, config.VARIANTS.items()):
                print(f"variant {name} built", flush=True)
        judge_variants()
