"""Builder of the anonymised data of the profitability module from the raw files.

Raw files (cash journals, weekly sheets of the mill 0097SAM, GERES payment schedule) with names and phone
numbers, hence kept on the author's computer, outside the repository. Reading of these files, selection of the
dates, amounts, a category and a short label only, and writing of plain CSV files in data/, with each productive
use named by its meter code, as in the DBSCAN-RAMP-PUE repository. Also reading of the daily energy of the
seasonal and monthly RAMP models of that repository (v1.0).

Run: python3 tools/prepare_data.py  (paths of the raw files and of the RAMP models at the top)
"""
import csv
import datetime
import json
import re
import unicodedata
from pathlib import Path

import openpyxl

HERE = Path(__file__).resolve().parents[1]
DATA = HERE / "data"
RAW = HERE.parents[1] / "Outil de rentabilité - PERESCUP" / "Module_rentabilite_RAMP" / "data"          # dated copies of 27/10/2026 (not in the repository)
RAMP_REPO = HERE.parent / "DBSCAN-RAMP-PUE_depose-GitHub_29112026"   # local copy of DBSCAN-RAMP-PUE v1.0

# The 8 productive uses: activity family, site and month of installation (with its source). Names of the raw
# sheets (names of the owners) read from a local file kept with the raw files.
PUES = {
    "0097SAM": dict(family="mill", site="SAM", installed="2025-12",
                source="business case of 08/12/2025 (date of the investment to confirm)"),
    "0043SAM": dict(family="mill", site="SAM", installed="2025-02",
                source="UPEs masterfile 1PWR-INC: motor of 25/02/2025"),
    "0154GBO": dict(family="mill", site="GBO", installed="2025-01",
                source="UPEs masterfile 1PWR-INC: mill of 24/01/2025"),
    "0243SAM": dict(family="tailoring", site="SAM", installed="2025-09",
                source="O&M register: machines of 10/09/2025"),
    "0242SAM": dict(family="cold", site="SAM", installed="2025-09",
                source="survey 02/2026: freezer bought 17/09/2025"),
    "0157GBO": dict(family="cold", site="GBO", installed="2025-09",
                source="O&M register: freezer, study start 16/09/2025 (DBSCAN-RAMP-PUE)"),
    "0245SAM": dict(family="cold", site="SAM", installed="2025-09",
                source="O&M register: freezer of 15/09/2025"),
    "0241SAM": dict(family="incubator", site="SAM", installed="2025-09",
                source="survey 02/2026: incubator bought 11/09/2025"),
}
LOCAL = json.loads((RAW / "raw_sheets_local.json").read_text(encoding="utf-8"))
for code, sheets in LOCAL["sheets"].items():
    PUES[code].update(sheets)
JOURNALS = RAW / LOCAL["journals_file"]
MILL_WEEKS = RAW / LOCAL["mill_weeks_file"]
SCHEDULE = RAW / LOCAL["schedule_file"]
LIFETIME = {"mill": 10, "cold": 10, "incubator": 10, "tailoring": 10}     # years (brick 6 of the method)

# Keywords of each category, searched in the label (without accents, lower case), in this order
CATEGORIES = [
    ("financing", ["pret", "apport", "part sociale", "accompte", "acompte", "appro caisse", "payement de dette",
                   "loyer equip", "location equip"]),
    ("electricity", ["credit elect", "elect", "achat de credit", "achat credit", "total credit"]),
    ("maintenance", ["aiguisage", "courroie", "huile machine", "reparation"]),
    ("other", ["salaire", "deplacement", "essence", "transport"]),
    ("purchase", ["achat", "matiere", "emballage", "provende", "produit", "comprime", "vilseline", "fil",
                  "popeline", "cahier", "poisson", "poulet", "sucre", "mais"]),
]


def plain(text):
    """Text without accents, in lower case, letters and spaces only."""
    text = unicodedata.normalize("NFKD", str(text or "")).encode("ascii", "ignore").decode().lower()
    return " ".join(re.sub(r"[^a-z ]", " ", text).split())


def number(value):
    """Amount of a cell: '475.000 CFA', '1 200' or 1200.0 read as a number; None for an empty or text cell."""
    if isinstance(value, (int, float)):
        return float(value)
    digits = re.sub(r"[^0-9,\-]", "", str(value or "")).replace(",", ".")
    try:
        return float(digits)
    except ValueError:
        return None


def day(value):
    """Date of a cell, written as a date or as text dd/mm/yyyy; None otherwise."""
    if isinstance(value, datetime.datetime):
        return value.date()
    match = re.match(r"(\d{1,2})/(\d{1,2})/(\d{4})", str(value or ""))
    return datetime.date(int(match[3]), int(match[2]), int(match[1])) if match else None


def category(label, cash_in, cash_out, instalments):
    """Category of a journal line; a bare 'loyer' counted as the lease for an amount close to an instalment."""
    text = plain(label)
    if not text and cash_out > 0 and any(abs(cash_out - a) <= 0.1 * a for a in instalments):
        return "financing"                                  # unlabelled line equal to an instalment
    if text.startswith("loyer") and not text.startswith("loyer equip"):
        close = any(abs(cash_out - a) <= 0.1 * a for a in instalments)
        return "financing" if close else "other"
    for name, keys in CATEGORIES:
        if any(k in text for k in keys):
            if cash_in > 0 and name != "financing":          # cash entry: sale for a goods label, check otherwise
                return "sale" if name == "purchase" else "check"
            return name
    if cash_in > 0:
        return "sale"
    return "check"                                          # expense without a known label


def payment_schedule(sheet):
    """Instalments of a payment sheet: number, due date, amount, date of payment."""
    rows, first = [], None                                  # first: column of the header "N°"
    for r in sheet.iter_rows(values_only=True):
        r = list(r) + [None] * 8
        if first is None:
            first = next((i for i, v in enumerate(r) if str(v).strip().upper() == "N°"), None)
            continue
        n, due, amount, paid = r[first], day(r[first + 1]), number(r[first + 2]), day(r[first + 4])
        if isinstance(n, (int, float)) and due and amount:
            rows.append(dict(number=int(n), due=due, amount=round(amount, 2), paid=paid or ""))
    return rows


def write(path, rows, fields):
    """List of dictionaries written as a CSV file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    print(f"{path.relative_to(HERE)}: {len(rows)} rows")


def sheet_value(sheet, labels, column, start):
    """Amount in a column of sheet 1, on the row with a label beginning with the given text; 0 when empty."""
    row = next(r for text, r in labels.items() if text.startswith(start))
    return number(sheet[f"{column}{row}"].value) or 0.0


def lease_and_equipment():
    """Equipment costs (schedule sheet 1, business case for 0097SAM) and instalments of each productive use."""
    book = openpyxl.load_workbook(SCHEDULE, data_only=True)
    first = book["Feuille 1"]
    labels = {plain(first[f"A{r}"].value): r for r in range(1, first.max_row + 1) if first[f"A{r}"].value}
    equipment, schedule = [], []
    for code, p in PUES.items():
        if p["column"]:
            price = sheet_value(first, labels, p["column"], "montant pour les investissements")
            other = sheet_value(first, labels, p["column"], "autres")
            working = sheet_value(first, labels, p["column"], "montant pour le fonds de roulement")
            lease_total = sheet_value(first, labels, p["column"], "montant de la location")
            months = sheet_value(first, labels, p["column"], "duree demandee")
            for item in payment_schedule(book[p["lease"]]):
                schedule.append(dict(code=code, **item))
            source = "GERES payment schedule, sheet 1"
        else:
            price, other, working, lease_total, months = 796500.0, 0.0, 0.0, 0.0, 0
            source = "business case of 08/12/2025, sheet of the mill (cell W8); no lease"
        equipment.append(dict(code=code, family=p["family"], site=p["site"], installed=p["installed"],
                              installed_source=p["source"], price=price, other_costs=other,
                              working_capital=working, lease_total=lease_total, lease_months=int(months),
                              lifetime_years=LIFETIME[p["family"]], cost_source=source))
    write(DATA / "equipment.csv", equipment, list(equipment[0]))
    write(DATA / "lease_schedule.csv", schedule, ["code", "number", "due", "amount", "paid"])
    return {code: [s["amount"] for s in schedule if s["code"] == code] for code in PUES}


def cash_journals(instalments):
    """One CSV per productive use: date, cash in, cash out, category and a short label (first three words)."""
    book = openpyxl.load_workbook(JOURNALS, data_only=True, read_only=True)
    for code, p in PUES.items():
        if not p["journal"]:
            continue
        rows = []
        for r in book[p["journal"]].iter_rows(min_row=4, max_col=5, values_only=True):
            r = list(r) + [None] * 5
            date = day(r[0])
            cash_in, cash_out = number(r[3]) or 0.0, number(r[4]) or 0.0
            if date is None or (cash_in == 0 and cash_out == 0):
                continue
            rows.append(dict(date=date, cash_in=cash_in, cash_out=cash_out,
                             category=category(r[2], cash_in, cash_out, instalments[code]),
                             label=" ".join(plain(r[2]).split()[:3])))
        write(DATA / "journals" / f"{code}.csv", rows, ["date", "cash_in", "cash_out", "category", "label"])


def mill_weeks():
    """Weekly sheets of the mill 0097SAM: milling fees (cash in), electricity credits and repairs (cash out)."""
    rows = []
    for ws in openpyxl.load_workbook(MILL_WEEKS, data_only=True):
        try:
            monday = datetime.datetime.strptime(ws.title.replace("MAJ", "").strip(), "%d-%m-%y").date()
        except ValueError:
            continue                                         # sheet without a week date
        fees = sum(number(ws[f"M{r}"].value) or 0 for r in (3, 4, 5))   # maize, yam chips, soaked maize
        if fees <= 0:
            continue                                         # empty week
        totals = {plain(ws[f"B{r}"].value): number(ws[f"J{r}"].value) or 0 for r in range(23, 27)}
        credit = next((v for k, v in totals.items() if k.startswith("credit")), 0)
        repair = next((v for k, v in totals.items() if k.startswith("depense")), 0)
        rows.append(dict(date=monday, cash_in=fees, cash_out=0.0, category="sale", label="milling fees week"))
        if credit:
            rows.append(dict(date=monday, cash_in=0.0, cash_out=credit, category="electricity",
                             label="electricity credit"))
        if repair:
            rows.append(dict(date=monday, cash_in=0.0, cash_out=repair, category="maintenance", label="repair"))
    write(DATA / "journals" / "0097SAM.csv", rows, ["date", "cash_in", "cash_out", "category", "label"])


def energy_models():
    """Energy of one day of each seasonal model (and of the May and October models at Gbowele) of DBSCAN-RAMP-PUE."""
    rows = []
    for unit, folder in (("season", "results_seasons"), ("month", "results")):
        with open(RAMP_REPO / folder / "targets" / "targets.csv", encoding="utf-8") as f:
            targets = {r["name"]: r for r in csv.DictReader(f)}
        for path in sorted((RAMP_REPO / folder / "calibration").glob("*.json")):
            name = path.stem
            code = name.split("__")[0]
            if code not in PUES or name not in targets:
                continue
            t = targets[name]
            month = t["period"][:7] if unit == "month" else ""
            if unit == "month" and not (PUES[code]["site"] == "GBO" and month[5:7] in ("05", "10")):
                continue                                     # monthly models: May and October at Gbowele only
            gap = json.loads(path.read_text(encoding="utf-8"))["criteria_seed_1"]["err_E_pct"]
            target = float(t["kWh_day"])
            rows.append(dict(code=code, unit=unit, model=name, season=t["season"],
                             season_year=t["season_year"], month=month, kWh_day_target=round(target, 4),
                             gap_pct=round(gap, 3), kWh_day_model=round(target * (1 + gap / 100), 4)))
    write(DATA / "energy_models.csv", rows, list(rows[0]))


def out_of_service():
    """Periods without operation of each productive use (list of DBSCAN-RAMP-PUE), for the rule OUTAGE_DAYS_RULE."""
    with open(RAMP_REPO / "results_seasons" / "targets" / "out_of_service.csv", encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f) if r["client"] in PUES]
    write(DATA / "out_of_service.csv", [dict(code=r["client"], start=r["start"], end=r["end"]) for r in rows],
          ["code", "start", "end"])


def tariffs():
    """Tariff schedule of the operator (tariff report of 28/10/2026, section 2)."""
    rows = [dict(start="2024-01-01", end="2025-05-15", F_per_kWh=237),
            dict(start="2025-05-16", end="2025-10-06", F_per_kWh=200),
            dict(start="2025-10-07", end="2035-12-31", F_per_kWh=160)]
    write(DATA / "tariffs.csv", rows, ["start", "end", "F_per_kWh"])


if __name__ == "__main__":
    instalments = lease_and_equipment()
    cash_journals(instalments)
    mill_weeks()
    energy_models()
    out_of_service()
    tariffs()
