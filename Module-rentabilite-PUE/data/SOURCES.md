# Data of the profitability module

All files are anonymised. Each productive use is named by its meter code (as in the DBSCAN-RAMP-PUE
repository, v1.0). The files contain no name, phone number or agent: only dates, amounts in F CFA, a category and a
short label of at most three words. The raw Excel files (with names) stay on the author's computer;
`tools/prepare_data.py` reads them and writes the files below.

| File | Origin | Content |
|---|---|---|
| `equipment.csv` | GERES payment schedule (27/10/2026), business case of 08/12/2025 (0097SAM), UPEs masterfile, O&M register, survey of 02/2026 | one row per productive use |
| `lease_schedule.csv` | payment sheet of each lease in the GERES schedule | one row per instalment |
| `journals/<code>.csv` | cash journals of the owners (27/10/2026); weekly sheets for 0097SAM | one row per journal line |
| `energy_models.csv` | DBSCAN-RAMP-PUE v1.0: targets and calibrated RAMP models | one row per seasonal or monthly model |
| `tariffs.csv` | tariff report of 28/10/2026, section 2 | tariff periods of the operator |
| `out_of_service.csv` | DBSCAN-RAMP-PUE v1.0: `results_seasons/targets/out_of_service.csv` | one row per period without operation |

## Columns

**equipment.csv**: `code` meter code; `family` mill, tailoring, cold or incubator; `site` SAM or GBO;
`installed` month of installation (YYYY-MM) and `installed_source` its source; `price` price of the
equipment (F CFA); `other_costs` other costs paid at the start; `working_capital` cash needed to start
(given back at the end); `lease_total` and `lease_months` amount and length of the lease; `lifetime_years`
life of the equipment; `cost_source` source of the amounts.

**lease_schedule.csv**: `code`; `number` of the instalment; `due` due date; `amount` (F CFA); `paid` date of
payment (empty when not paid).

**journals/<code>.csv**: `date`; `cash_in` and `cash_out` (F CFA); `category`; `label` first three words of
the line (lower case, no accents); fixed labels for the weekly sheets of 0097SAM ("milling fees week",
"electricity credit", "repair"). Categories: `sale`; `purchase` (goods resold or raw materials);
`electricity`; `maintenance`; `other` (wages, travel); `financing` (loans, down payments, deposits,
instalments: left out of the charges); `check` (expense without a known label, or cash entry with a label other than goods: left out).

**energy_models.csv**: `code`; `unit` season or month; `model` name of the RAMP model; `season` and
`season_year` (for a monthly model, season "outside the seasons" and the year of the month); `month`
(YYYY-MM, monthly models of May and October at Gbowele only, empty for a seasonal model); `kWh_day_target` energy of one day of
the target; `gap_pct` gap of the model to the target (%); `kWh_day_model` energy of one day of the model,
equal to `kWh_day_target × (1 + gap_pct/100)`.

**tariffs.csv**: `start`, `end`, `F_per_kWh` tariff of the period.

**out_of_service.csv**: `code`; `start` and `end`, first and last day without operation. Used only with the
rule `OUTAGE_DAYS_RULE` of `src/config.py`.
