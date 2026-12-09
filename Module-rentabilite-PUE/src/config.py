"""Settings of the profitability module, in one place (method of 28/11/2026, bricks 1 to 11)."""
import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
TABLES = ROOT / "results" / "tables"
FIGURES = ROOT / "results" / "figures"

# Base case
HORIZON = 120                          # months of the analysis (10 years)
DISCOUNT = 0.10                        # discount rate per year, without inflation (business case of 12/2025)
SCHEDULE_END = datetime.date(2026, 10, 31)   # last day of the known tariff schedule
FUTURE_TARIFF = 160.0                  # F CFA/kWh for every day after the schedule
MINIMUM_WAGE = 52000.0                 # F CFA per month, Benin minimum wage (decree 2022-692): wage of one worker
                                       # of the activity in npv_with_minimum_wage, upper bound of the labour cost

# Revenue: per kWh for the activities with sales in proportion to the energy, mean monthly sales for the others
PRODUCTION = ("mill", "tailoring")
LAST_SALE_MARGIN = 3                   # days allowed between the last sale and the end of a complete month

# Uncertainty
SENSITIVITY_FACTORS = (0.5, 1.5)       # low and high factors of energy, revenue, margin, maintenance, other costs
PRICE_FACTOR = 1.5                     # high factor of the equipment price
RATE_RANGE = (0.02, 0.18)              # low and high discount rates per year
GROWTH_HIGH = 0.025                    # growth per year of the high case
EXTRA_PRICES = {"0154GBO": 850000.0}   # other price in the UPEs masterfile of 1PWR-INC (F CFA)
DRAWS = 10000                          # Monte Carlo draws (Lukuyu et al. 2019)
HALF_WIDTH = 0.5                       # relative half width of the energy, maintenance and other-cost draws
SEED = 2026                            # seed of the random draws, for identical results from one run to the next
TARIFFS_TESTED = [140, 160, 180, 200, 220, 237]   # future tariffs of the chance curves (F CFA/kWh)
DRAWS_PER_TARIFF = 2000                # draws for each point of the chance curves
TARIFF_SEARCH = (0.0, 1000.0)          # bounds of the break-even tariff search (F CFA/kWh)
REVENUE_SEARCH = 3.0                   # upper bound of the minimum revenue search, times the base revenue
ENERGY_SEARCH = (0.01, 5.0)            # bounds of the energy threshold search, times the base energy
IRR_GRID = (-0.05, 0.05, 1.0)          # monthly rates of the IRR grid: lowest, end of the fine part, highest

# Two rules under review, off in the validated method
SALE_DAYS_RULE = False                 # complete month only with sales on half of its days (daily journals of mills and cold)
DAILY_SALES = ("mill", "cold")         # families selling every day
WEEKLY_SHEETS = ("0097SAM",)           # journal made of weekly sheets, never subject to the sale-day rule
OUTAGE_DAYS_RULE = False               # outage days of DBSCAN-RAMP-PUE out of the energy behind the revenue per kWh

# Productive use of the worked example (sensitivity figure)
EXAMPLE = "0097SAM"
