"""Step 1: inputs of each productive use (bricks 1 to 5 and 8 of the method).

Energy of each day from the seasonal RAMP models of DBSCAN-RAMP-PUE (monthly models in May and October at Gbowele),
electricity bill day by day at the tariff of that day, revenue and charges from the complete months of the
cash journal. Every input from the CSV files of data/.
"""
import functools

import pandas as pd

import config

equipment = pd.read_csv(config.DATA / "equipment.csv").set_index("code")
leases = pd.read_csv(config.DATA / "lease_schedule.csv", parse_dates=["due"])
tariffs = pd.read_csv(config.DATA / "tariffs.csv", parse_dates=["start", "end"])
models = pd.read_csv(config.DATA / "energy_models.csv")
outages = pd.read_csv(config.DATA / "out_of_service.csv", parse_dates=["start", "end"])

# Season before each season, for a productive use without a model in one season (0245SAM, mid-July to mid-September)
PREVIOUS = {"dry mid Jul-mid Sep": "rainy Apr-mid Jul", "rainy mid Sep-Oct": "dry mid Jul-mid Sep",
            "dry Nov-Mar": "rainy mid Sep-Oct", "rainy Apr-mid Jul": "dry Nov-Mar",
            "rainy Jun-Sep": "dry Nov-Apr", "dry Nov-Apr": "rainy Jun-Sep"}


def season_of(day, site):
    """Season and season year of a day (calendar of DBSCAN-RAMP-PUE).

    ("month", "YYYY-MM") in May and October at Gbowele."""
    m, d = day.month, day.day
    if site == "GBO":
        if m in (5, 10):
            return "month", f"{day.year}-{m:02d}"
        if m >= 11 or m <= 4:
            return "dry Nov-Apr", day.year if m >= 11 else day.year - 1
        return "rainy Jun-Sep", day.year
    if m >= 11 or m <= 3:
        return "dry Nov-Mar", day.year if m >= 11 else day.year - 1
    if m < 7 or (m == 7 and d <= 15):
        return "rainy Apr-mid Jul", day.year
    if m < 9 or (m == 9 and d <= 15):
        return "dry mid Jul-mid Sep", day.year
    return "rainy mid Sep-Oct", day.year


@functools.lru_cache(maxsize=None)
def model_energy(code, season, year):
    """Energy of one day (kWh) in the model of a season, or of a May or October month at Gbowele.

    Model of that year when available, otherwise model of the closest year (the later year on a tie);
    model of the previous season for a season without any model."""
    if season == "month":
        rows = models[(models["code"] == code) & (models["unit"] == "month") &
                      (models["month"].str[5:7] == year[5:7])].copy()
        rows["year"] = rows["month"].str[:4].astype(int)
        year = int(year[:4])
    else:
        rows = models[(models["code"] == code) & (models["unit"] == "season") & (models["season"] == season)].copy()
        if rows.empty:
            return model_energy(code, PREVIOUS[season], year)
        rows["year"] = rows["season_year"].astype(int)
    rows["distance"] = (rows["year"] - year).abs() - 0.1 * (rows["year"] > year)
    return float(rows.sort_values("distance")["kWh_day_model"].iloc[0])


def running(code, day):
    """False on a day of the list of outages of DBSCAN-RAMP-PUE."""
    rows = outages[outages["code"] == code]
    return not ((rows["start"].dt.date <= day) & (rows["end"].dt.date >= day)).any()


def tariff_on(day):
    """Tariff of the schedule on a given day (F CFA/kWh)."""
    row = tariffs[(tariffs["start"].dt.date <= day) & (tariffs["end"].dt.date >= day)]
    return float(row["F_per_kWh"].iloc[0])


def month_energy(code, month, running_days_only=False):
    """Energy of a month (kWh), its bill over the days of the schedule (F CFA) and its energy after the schedule.

    Day by day, with the tariff of each day (brick 8). Outage days left out on request (revenue per kWh only)."""
    energy = known_bill = future_energy = 0.0
    for day in pd.date_range(month.start_time, month.end_time.normalize()).date:
        if running_days_only and not running(code, day):
            continue
        e = model_energy(code, *season_of(day, equipment.loc[code, "site"]))
        energy += e
        if day <= config.SCHEDULE_END:
            known_bill += e * tariff_on(day)
        else:
            future_energy += e
    return energy, known_bill, future_energy


def journal_months(code):
    """Sales, purchases, maintenance and other costs of each complete month of the journal (F CFA).

    Complete month: journal already running on its first day, last sale at most LAST_SALE_MARGIN days before its end.
    Electricity, financing lines (loans, down payments, instalments) and unclear lines left out (brick 5)."""
    j = pd.read_csv(config.DATA / "journals" / f"{code}.csv", parse_dates=["date"])
    j["month"] = j["date"].dt.to_period("M")
    sales = j[j["category"] == "sale"]
    table = pd.DataFrame({
        "sales": sales.groupby("month")["cash_in"].sum(),
        "purchases": j[j["category"] == "purchase"].groupby("month")["cash_out"].sum(),
        "maintenance": j[j["category"] == "maintenance"].groupby("month")["cash_out"].sum(),
        "other": j[j["category"] == "other"].groupby("month")["cash_out"].sum()}).fillna(0.0)
    last_sale = sales["date"].max()
    complete = [m for m in table.index if j["date"].min() <= m.start_time
                and last_sale >= m.end_time - pd.Timedelta(days=config.LAST_SALE_MARGIN)]
    daily = equipment.loc[code, "family"] in config.DAILY_SALES and code not in config.WEEKLY_SHEETS
    if config.SALE_DAYS_RULE and daily:
        sale_days = sales.groupby("month")["date"].nunique()
        complete = [m for m in complete if sale_days.get(m, 0) >= m.days_in_month / 2]
    return table.loc[complete]


def revenue_inputs(code):
    """Base values of the revenue and of the charges (bricks 4 and 5), with their monthly values for the ranges."""
    months = journal_months(code)
    months["energy"] = [month_energy(code, m, config.OUTAGE_DAYS_RULE)[0] for m in months.index]
    production = equipment.loc[code, "family"] in config.PRODUCTION
    out = {"months": months, "production": production,
           "share_purchases": months["purchases"].sum() / months["sales"].sum(),
           "maintenance": months["maintenance"].mean(), "other": months["other"].mean(),
           "margin_monthly": 1 - months["purchases"] / months["sales"]}
    if production:
        out["revenue_base"] = months["sales"].sum() / months["energy"].sum()      # F CFA per kWh
        out["revenue_monthly"] = months["sales"] / months["energy"]
    else:
        out["revenue_base"] = months["sales"].mean()                              # F CFA per month
        out["revenue_monthly"] = months["sales"]
    return out
