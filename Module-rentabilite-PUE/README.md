# Profitability of productive uses of electricity (PUE)

Monthly cash-flow model of eight productive uses of electricity (three grain mills, one tailoring shop, three
freezers, one poultry incubator) on two rural solar mini-grids in Benin, Samionta and Gbowele. The module
answers one question for the owner of each equipment: does the activity pay back its equipment, and does its
margin cover the monthly instalment of the lease?

- **Energy**: seasonal RAMP models calibrated on the 15-minute meter data of each appliance (monthly models for
  May and October at Gbowele), from the [DBSCAN-RAMP-PUE](../DBSCAN-RAMP-PUE) folder of this repository.
- **Revenue and charges**: complete months of the cash journal of each owner. Revenue per kWh for the mills and
  the tailoring shop; mean monthly sales for the freezers and the incubator.
- **Price and financing**: payment schedule of the lease of each equipment.
- **Results**: net present value, internal rate of return, discounted payback and profitability index over
  10 years; monthly check of the margin against the instalment; sensitivity one value at a time; Monte Carlo
  (10 000 draws); break-even tariff, minimum revenue and energy threshold.

The code follows the method document *Méthodologie du module de rentabilité* (28/11/2026, in French), built in
bricks numbered 1 to 12 (brick 12, a validation on later journals, still to come); comments cite them as
"brick N". The RAMP models and the list of outage days come from version v1.0 of DBSCAN-RAMP-PUE.

## Contents

| Path | Content |
|---|---|
| `src/config.py` | every setting of the method: horizon, discount rate, future tariff, draws, two rules under review |
| `src/step1_inputs.py` | step 1: energy and bill of each day, revenue and charges of the complete journal months |
| `src/step2_cash_flows.py` | step 2: monthly cash flows, indicators, coverage of the instalments |
| `src/step3_uncertainty.py` | step 3: sensitivity, Monte Carlo, thresholds |
| `src/step4_figures.py` | step 4: the three figures |
| `src/run.py` | whole chain; tables in `results/tables`, figures in `results/figures` |
| `notebooks/profitability_module.ipynb` | key results with two checks, tables and figures |
| `data/` | anonymised inputs (meter codes only), described in `data/SOURCES.md` |
| `results/` | tables (CSV) and figures written by `src/run.py` |
| `tools/prepare_data.py` | offline tool, not needed to rerun the module: raw files to `data/` |
| `LICENSE` | EUPL-1.2 |

## Run

```
pip install -r requirements.txt
python3 src/run.py
jupyter lab notebooks/profitability_module.ipynb
```

The script takes about 15 seconds. The notebook runs the same chain in its second cell and shows the results.

## Settings

All settings of the method are in `src/config.py`. Two rules under review are off by default, so that the default run
follows the validated method:

- `SALE_DAYS_RULE`: a journal month counts as complete only with sales noted on at least half of its days
  (daily journals of the mills and the freezers);
- `OUTAGE_DAYS_RULE`: outage days of the meter series left out of the energy behind the revenue per kWh.

## Data

The raw files (cash journals, weekly sheets of one mill, payment schedule) hold names and phone numbers and
stay offline. `tools/prepare_data.py` keeps only dates, amounts, a category and a short label, and names each
productive use by its meter code, as in DBSCAN-RAMP-PUE.

## Licence

European Union Public Licence v1.2 (EUPL-1.2), as RAMP. See `LICENSE`.
