"""Mean daily profile of any RAMP input file written by the chain.

Run: python src/simulate.py results/reference_season/ramp_inputs/0043SAM__dry_season.py"""
import config                                      # settings of the method (first, before numpy)
import argparse                                    # reading of the command-line options
from pathlib import Path                           # paths of files and folders
import common                                      # RAMP engine and its runs

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("file", help="RAMP input file (it defines declare(user))")
    parser.add_argument("--seed", type=int, default=config.CHECK_SEEDS[0], help="seed of the first run")
    parser.add_argument("--runs", type=int, default=1, help="runs of 480 days")
    args = parser.parse_args()                                           # reading of the options
    if args.seed <= 0:                                                   # RAMP ignores a seed of 0
        raise SystemExit("--seed: a positive whole number is needed")
    days = common.simulate(Path(args.file).read_text(), args.seed, args.runs)   # days simulated by the RAMP engine
    print(days.mean(axis=0).round(1))                                    # mean of the 96 slots (W)
