"""Whole chain, from the meter series to the published results, step after step.

Steps: 1 data and targets (step 1); 2 monthly calibration of every target, several at a time (step 2);
3 analyses (step 3); 4 figures (step 4); 5 justification (step 5).
A target whose result file and profile already exist is skipped, so a stopped chain can restart.
Run: python src/run.py [--from 1] [--to 5] [--workers 14]
Seasonal study (one target per season of each year, results in results_seasons/): TARGET_UNIT=season
python src/run.py --to 4, then python src/seasons_vs_months.py for its comparison with the monthly models."""
import config                                      # settings of the method (first, before numpy)
import argparse                                    # reading of the command-line options
import os                                          # number of processors of the computer
import subprocess                                  # run of the steps
import sys                                         # path of the Python interpreter
from concurrent.futures import ThreadPoolExecutor  # several targets at the same time
from pathlib import Path                           # paths of files and folders
import pandas as pd                                # tables of data (DataFrame)

HERE = Path(__file__).resolve().parent             # folder src/


def step(script, *options):
    """One step in the foreground; end of the chain on a failure of the step."""
    print(f"\n=== {script} {' '.join(options)}", flush=True)             # name of the step on the screen
    subprocess.run([sys.executable, str(HERE / script), *options], check=True)   # run of the step


def calibrate(workers):
    """Step 2 for every target to calibrate, several targets at a time, one log file per target."""
    t = pd.read_csv(config.TARGETS / "targets.csv")                      # targets of step 1
    t = t[t.status == "to calibrate"]
    # Families with a discontinuous duty cycle first (twice as many settings in 2.2): no long target left
    # alone at the end of the chain
    first = t.family.isin(config.DISCONTINUOUS_FAMILIES)                 # True for those families
    names = list(t[first]["name"]) + list(t[~first]["name"])             # names of the targets, in that order
    logs = config.CALIBRATION / "logs"                                   # folder of the log files
    logs.mkdir(parents=True, exist_ok=True)

    def one(name):
        """Step 2 for one target, unless already done; return code of the run."""
        if all((config.CALIBRATION / f"{name}{end}").exists() for end in (".json", "_profile.npy")):
            return name, 0                                               # target already calibrated: skipped
        with open(logs / f"{name}.log", "w") as log:                     # messages of the step in its log
            code = subprocess.run([sys.executable, str(HERE / "step2_calibration.py"), name],
                                  stdout=log, stderr=subprocess.STDOUT).returncode   # run of step 2
        return name, code                                                # target and return code

    print(f"\n=== step 2: {len(names)} targets into {config.CALIBRATION}", flush=True)
    with ThreadPoolExecutor(workers) as pool:                            # one target per processor
        for n, (name, code) in enumerate(pool.map(one, names), start=1):  # results in the order of the targets
            print(f"   {n}/{len(names)} {name} {'done' if code == 0 else 'FAILED, see its log'}", flush=True)
            if code != 0:                                                # chain stopped on a failure
                raise SystemExit(f"{name} failed: see {logs / (name + '.log')}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--from", dest="start", type=int, default=1, help="first step of the chain (1 to 5)")
    parser.add_argument("--to", dest="end", type=int, default=5, help="last step of the chain (1 to 5)")
    parser.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) - 2),
                        help="targets calibrated at the same time, one processor each")
    args = parser.parse_args()                                           # reading of the options
    stages = range(args.start, args.end + 1)
    if 1 in stages:                                                      # step 1, data and targets
        step("step1_data.py")
    if 2 in stages:                                                      # step 2, calibration
        calibrate(args.workers)
    if 3 in stages:                                                      # step 3, analyses
        step("step3_analysis.py")
    if 4 in stages:                                                      # step 4, figures
        step("step4_figures.py")
    if 5 in stages and config.TARGET_UNIT == "month":                    # step 5, justification of the monthly study
        step("step5_sensitivity.py", "--workers", str(args.workers))
    print("\nchain finished", flush=True)                                # end of the chain
