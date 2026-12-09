"""Settings of the whole method, in one place.

Every step file reads its settings here; the list of the appliances is in config/clients.csv.
Change a value here to change it everywhere."""
import os                                          # environment of the numerical libraries
from pathlib import Path                           # paths of files and folders

# One processor for the numerical libraries, for the same results on every computer (this file is
# imported before numpy by every step file)
os.environ.setdefault("OMP_NUM_THREADS", "1")

# ---------------------------------------------------------------------------------------------
# Folders
# ---------------------------------------------------------------------------------------------
ROOT = Path(__file__).resolve().parent.parent      # root of the repository
DATA = ROOT / "data"                               # meter series, data/<family>/<client>/<client>.csv
CLIENTS_FILE = ROOT / "config" / "clients.csv"     # one row per appliance
# Unit of the targets: "month" (each month of each year, the main study) or "season" (each season of each
# year, the seasonal study), read from the environment variable TARGET_UNIT, "month" when it is not set;
# for instance: TARGET_UNIT=season python src/run.py --to 4
TARGET_UNIT = os.environ.get("TARGET_UNIT", "month")
RESULTS_OF = {"month": ROOT / "results", "season": ROOT / "results_seasons"}   # results of each unit
RESULTS = RESULTS_OF[TARGET_UNIT]                  # every result of the chain, for the unit of this run
TARGETS = RESULTS / "targets"                      # outputs of step 1
CALIBRATION = RESULTS / "calibration"              # outputs of step 2
ANALYSIS = RESULTS / "analysis"                    # outputs of step 3
FIGURES = RESULTS / "figures"                      # outputs of step 4
SENSITIVITY = RESULTS / "sensitivity"              # outputs of step 5

# ---------------------------------------------------------------------------------------------
# Time and calendar
# ---------------------------------------------------------------------------------------------
SLOT_MIN = 15                                      # length of a slot (min)
SLOTS_PER_DAY = 96                                 # 24 h of 15-minute slots
SLOTS = [f"slot_{i}" for i in range(SLOTS_PER_DAY)]   # names of the 96 power columns
LOCAL_TIME = "Etc/GMT-1"                           # Benin local time, UTC+1 all year
# Strict calendar of the seasons of each site, from the Government of Benin: Samionta in the south,
# Gbowele in the centre. Each season: name, first day and last day ("MM-DD"); a season from November
# to March or April belongs to the year of its November.
SEASONS = {"SAM": [("dry Nov-Mar", "11-01", "03-31"), ("rainy Apr-mid Jul", "04-01", "07-15"),
                   ("dry mid Jul-mid Sep", "07-16", "09-15"), ("rainy mid Sep-Oct", "09-16", "10-31")],
           "GBO": [("dry Nov-Apr", "11-01", "04-30"), ("rainy Jun-Sep", "06-01", "09-30")]}
OUTSIDE_SEASONS = "outside the seasons"            # May and October at Gbowele, not classified by the calendar
SPLIT_MONTHS = {"SAM": (7, 9)}                     # months split at the 15th, where a season starts mid-month
TARIFF_CHANGES = ("2025-05-16", "2025-10-07")      # tariff drops of the operator, kept apart from the seasons

# ---------------------------------------------------------------------------------------------
# Step 1.1, clean days
# ---------------------------------------------------------------------------------------------
MAX_RECORD_S = 900                                 # longest integration period of a record (s)
MAX_GAP_MIN = 30                                   # longest gap filled by interpolation (min), PNNL-24331
NOMINAL_VOLTAGE = 230.0                            # declared voltage of the mini-grids (V)
SUPPLY_OFF_V = 0.01 * NOMINAL_VOLTAGE              # supply interruption below 1 % of it (EN 50160)

# ---------------------------------------------------------------------------------------------
# Step 1.2, running days, out-of-service periods, targets and DBSCAN
# ---------------------------------------------------------------------------------------------
# Running threshold: computed for each client from its own meter series (step1_data.running_threshold), unless
# config/clients.csv gives one set by hand (column running_threshold_W)
RUNNING_FACTOR = 1.0                               # multiplier of the thresholds (0.5 and 1.5 in step 5)
OUT_OF_SERVICE_DAYS = 21                           # shortest run of days without running, out of service
DBSCAN_MIN_SAMPLES = 5                             # DBSCAN: days in a dense neighbourhood, the day included
EPS_MARGIN = 1e-9                                  # DBSCAN: relative margin on eps, a day at exactly eps is a neighbour
PCA_COMPONENTS = 3                                 # principal components of the shape of the days
DESCRIPTOR_DAY = (24, 72)                          # slots of the daytime share of the energy, 6:00 to 18:00
MAX_ATYPICAL_SHARE = 0.10                          # above this energy share, the atypical days are all kept
MIN_RUNNING_DAYS = 10                              # fewest retained running days for a calibration

# ---------------------------------------------------------------------------------------------
# Step 1.3, sampling error of each target
# ---------------------------------------------------------------------------------------------
BOOTSTRAP_DRAWS = 10_000                           # bootstrap draws of each target
BLOCK_DAYS = 3                                     # days per block of the circular block bootstrap
NOISE_SEED = 20260919                              # seed of the bootstrap, combined with the target name
CHANCE_PERCENTILE = 100 * (1 - 0.05 / 6)           # 99.17th percentile: Bonferroni over the six criteria
LOCAL_PERCENTILE = 95                              # percentile of the local shape, for the note J only
LOCAL_FLOOR = 0.02                                 # floor of the local noise, share of the amplitude
BAND_PERCENTILES = (5, 95)                         # band of the sampling error in the figures

# ---------------------------------------------------------------------------------------------
# Step 1.4, p_i2 of RAMP (power of the second part of the duty cycles), measured at the meter
# ---------------------------------------------------------------------------------------------
FULL_SLOT_SHARE = 0.9                              # mean current / maximum current of a slot of constant state
OTSU_BINS = 64                                     # bins of the histogram of Otsu's method

# ---------------------------------------------------------------------------------------------
# Simulation by RAMP
# ---------------------------------------------------------------------------------------------
SIM_START = "2024-01-01"                           # first simulated day (dropped: empty start of the engine)
SIM_DAYS = 480                                     # simulated days kept per run
CHECK_RUNS = 20                                    # runs of 480 days for a check (9 600 days)
CHECK_SEEDS = (1042, 98765)                        # seeds of the two checks of sub-step 2.5

# ---------------------------------------------------------------------------------------------
# Step 2, calibration of one target
# ---------------------------------------------------------------------------------------------
N_WINDOWS = (1, 2, 3)                              # 2.1 numbers of windows tried
USEFUL_SHARE = 0.02                                # 2.1 useful slots: above 2 % of the peak of the profile
LEVEL_QUANTILES = 12                               # 2.1 candidate levels, quantiles of the useful slots
MIN_SPLIT_MIN = 30                                 # 2.1 shortest range split in two to make a third cycle (min)
N_CYCLES = 3                                       # 2.1 cycles of the staircase (RAMP allows up to 3)
MAX_RANGES = 2                                     # 2.1 ranges per cycle at most (RAMP rule)
STAIRCASE_STARTS, STAIRCASE_ROUNDS = 40, 15        # 2.1 starting levels and alternations of the staircase
WINDOW_SHARES = (1.0, 0.75)                        # 2.2 func_time as a share of the span of the windows
VARIABILITY = (0.0, 0.1)                           # 2.2 values of random_var_w
ORDERS_KEPT = 2                                    # 2.2 best orders of the cycles kept for the grid
BASE_FUNC_CYCLE = 15                               # 2.2 func_cycle of the comparison of the orders (min)
DISCONTINUOUS_FAMILIES = ("grain_milling", "tailoring")   # 2.2 families also tried with a discontinuous duty cycle
N_KEPT = 5                                         # 2.2 candidates passed to 2.3
DURATIONS = (5, 10, 15, 30, 60)                    # 2.2 grid of func_cycle (min)
UNIT_RUNS = 10                                     # 2.2 runs of the occupancy profile of each cycle
PEL_WEIGHT = 0.5                                   # J: weight of the worst one-hour smoothed gap
LOCAL_WEIGHT = 0.1                                 # J: weight of the local shape beyond its noise threshold
ENERGY_WEIGHT, ENERGY_TOLERANCE = 0.1, 5.0         # J: weight of the energy gap beyond 5 %
PENALTY_WEIGHT = 0.1                               # J: weight of LDC, FFT, peak and load factor beyond their thresholds
SHORT_PERIOD = 15                                  # 2.3 short period of the cycles (min), in competition
LONG_PERIOD = {1: 30, 0: 60}                       # 2.3 long period (min), continuous duty cycle or not
P_I2_CAP = 0.8                                     # 2.3 p_i2 at most 0.8 x the lowest level
FIXED_POINT_ROUNDS = (4, 2)                        # 2.3 and 2.4 iterations of the fixed point
FIXED_POINT_RUNS = 4                               # runs per iteration of the fixed point
RATIO_BOUNDS, DUTY_BOUNDS = (0.3, 3.0), (1e-3, 0.95)   # bounds of the correction and of a duty cycle
BORDER_PASSES, BORDER_RUNS = 3, 4                  # 2.4 passes over the borders, runs per trial
BORDER_GAIN = 1e-4                                 # 2.4 smallest drop of J for a kept move of a border
SEEDS = {"unit": 424242, "fixed_23": 777, "borders": 31000, "fixed_24": 787, "arbitration": 555000}
FULL_USE = 0.95                                    # occasional_use of 1 above this share of running days

# ---------------------------------------------------------------------------------------------
# Six criteria of the shape, reported with the sampling error; their thresholds (start at 10 %,
# raised by the sampling error, two caps) only weigh the excess of a candidate in the note J of step 2
# ---------------------------------------------------------------------------------------------
CRITERIA = ("NRMSE", "LDC_err", "FFT_err", "err_E_pct", "err_P_pct", "err_LF")   # names of the six criteria of the shape
NOMINAL = {"NRMSE": 0.10, "LDC_err": 0.10, "FFT_err": 0.10, "err_E_pct": 10.0, "err_P_pct": 10.0, "err_LF": 0.10}
CAPS = {"NRMSE": 0.20, "err_E_pct": 20.0}          # thresholds never above these values
PEAK_BOUND = 0.99                                  # largest peak threshold used for the load factor
LF_BOUND = 1.0                                     # largest possible gap of the load factor
HARMONICS = 10                                     # daily harmonics of the FFT criterion

# ---------------------------------------------------------------------------------------------
# Step 3, seasonality
# ---------------------------------------------------------------------------------------------
MIN_SEASON_DAYS = 10                               # fewest retained days of a season-year in a comparison
FAMILY_RISK = 0.10                                 # risk of at least one difference established wrongly, for each test
PERMUTATIONS = 10_000                              # permutations of each test between two seasons
INTERVAL_PERCENTILES = (5, 95)                     # descriptive 90 % intervals

# ---------------------------------------------------------------------------------------------
# Step 5, justification
# ---------------------------------------------------------------------------------------------
TEST_POPULATION_DAYS = 60                          # season-years used as known truth, at least this many days
TEST_MONTH_DAYS = (22, 11)                         # days of the months drawn from a known truth
TEST_MONTHS = 200                                  # months drawn from each known truth
SERIES_MEAN_DAYS = 4                               # mean length of the series of consecutive days (block check)
# Variants of the settings without a published value (name -> {setting: value})
VARIANTS = {"running_x0.5": {"RUNNING_FACTOR": 0.5}, "running_x1.5": {"RUNNING_FACTOR": 1.5},
            "out_of_service_14": {"OUT_OF_SERVICE_DAYS": 14}, "out_of_service_28": {"OUT_OF_SERVICE_DAYS": 28},
            "min_samples_3": {"DBSCAN_MIN_SAMPLES": 3}, "min_samples_8": {"DBSCAN_MIN_SAMPLES": 8},
            "components_2": {"PCA_COMPONENTS": 2}, "components_4": {"PCA_COMPONENTS": 4},
            "atypical_5pct": {"MAX_ATYPICAL_SHARE": 0.05}, "atypical_20pct": {"MAX_ATYPICAL_SHARE": 0.20}}
TEST_SEED = 12345                                  # seed of the tests of step 5

# ---------------------------------------------------------------------------------------------
# Figures
# ---------------------------------------------------------------------------------------------
FAMILY_NAMES = {"cold_chain": "freezer", "grain_milling": "grain mill", "poultry_incubation": "incubator",
                "tailoring": "tailoring machines"}
FAMILY_ORDER = ("cold_chain", "grain_milling", "poultry_incubation", "tailoring")   # order of the families
SEASON_COLOURS = {"dry Nov-Mar": "#c8742c", "rainy Apr-mid Jul": "#2a9d6f", "dry mid Jul-mid Sep": "#e3b23c",
                  "rainy mid Sep-Oct": "#1f6fb4", "dry Nov-Apr": "#c8742c", "rainy Jun-Sep": "#2a9d6f",
                  OUTSIDE_SEASONS: "#9e9e9e"}      # one colour per season
MEASURED, AREA, MODEL, BAND = "#222222", "#e6e1d8", "#1f6fb4", "#9e9e9e"   # measured line and area, model, noise
SEASON_MODEL = "#d0711b"                           # model of the season, in the figures of the seasonal study
FAMILY_COLOURS = {"cold_chain": "#2a78d6", "grain_milling": "#eb6834", "poultry_incubation": "#1baf7a",
                  "tailoring": "#8e5cc2"}   # one colour per family
ABOVE, BELOW = "#6f9fcf", "#c0504d"                # model above, model below the measurement
CYCLE_COLOURS = ["#e39b1b", "#7b4fa3", "#2a9d6f"]  # colours of the three cycles in the plates
FIGURE_STYLE = {"font.size": 10, "legend.fontsize": 9, "axes.spines.top": False, "axes.spines.right": False,
                "axes.grid": True, "grid.alpha": 0.3, "savefig.dpi": 120}
