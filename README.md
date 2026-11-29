# DBSCAN-RAMP-PUE

Monthly calibration of the RAMP stochastic load model [Lombardi et al. 2019] on 15-minute meter data of
productive uses of electricity (grain mills, freezers, poultry incubators, tailoring machines) on two rural mini-grids in
Benin, Samionta (south) and Gbowele (centre). One RAMP input file is calibrated for each appliance and
each month of each year; at Samionta, July and September are split at the 15th, where the calendar of
the seasons of the south changes season. The nameplate power of each appliance is entered in RAMP, and
every other parameter is fitted to the measured mean day of the month.

The search of the calibration simulates with a replica of the RAMP engine (`src/replica.py`) that
makes the same random draws as the engine, in the same order, and so gives the same simulated days,
value for value, about a hundred times faster (median ratio 104 over the first model of each appliance);
the final check of each model is simulated by RAMP itself, which also checks the replica on every model.

Each model is described by six criteria (NRMSE, load duration curve, daily harmonics, energy, peak, load factor),
without a verdict: no published source gives a limit for one appliance over one month at 15 minutes. Every
criterion is shown next to the sampling error of its target: a block bootstrap of the days of the month measures
how far even a perfect model can lie from the measured mean day, and so what each month can judge. The monthly data
also give the seasonality of each use. Only meters dedicated to the income-generating activity are kept. The meter
series run to 31 October 2026.

## Contents

| Path | Content |
|---|---|
| `config/clients.csv` | one row per appliance: family, site, nameplate, dates (see `config/README.md`) |
| `src/config.py` | every setting of the method, in one place, including the calendar of the seasons of each site |
| `src/step1_data.py` | step 1: clean days, monthly targets and DBSCAN, sampling error and thresholds, measured p_i2 |
| `src/step2_calibration.py` | step 2: calibration of one target and its final check |
| `src/replica.py` | replica of the RAMP engine used by the search of step 2 (same days, faster) |
| `src/step3_analysis.py` | step 3: table of the models, monthly indicators, seasons |
| `src/step4_figures.py` | step 4: one plate per model, seasonality figures, tables of the notebook |
| `src/step5_sensitivity.py` | step 5: justification of the method on the data of this version |
| `src/run.py` | the whole chain, in the order of the steps |
| `src/seasons_vs_months.py` | seasonal study: comparison of the seasonal models with the monthly models |
| `src/simulate.py` | mean profile of any RAMP input file written by the chain |
| `data/<family>/<client>/<client>.csv` | meter series |
| `ramp/` | RAMP engine 0.5.2 |
| `results/` | targets, models and their RAMP input files, analyses, figures |
| `notebooks/results.ipynb` | key results: every model with its target and its six criteria, their variation, seasonality |
| `results_seasons/` | seasonal study: targets, models, plates, comparison with the monthly models |

## Quick start

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python src/run.py --to 1               # step 1: days, targets, sampling error (about two minutes)
.venv/bin/python src/run.py --from 2 --workers 14   # calibration, analyses, figures, justification (about forty minutes)
```

A target whose result file and profile already exist is skipped, so a stopped chain restarts where it
stopped; move `results/` aside before a full new run. The RAMP input file of every model is in
`results/calibration/ramp_inputs/`, for instance:

```bash
.venv/bin/python src/simulate.py results/calibration/ramp_inputs/0043SAM__2025-03.py
```

## Seasonal study

The same chain with one target per season of each year (calendar `SEASONS` of `src/config.py`) instead of one per
month; only the target changes. Steps 1 to 4 (table of the models and plates only, since the other analyses and step 5
concern the monthly study), then the comparison with the monthly models (`results/` must hold the monthly study):

```bash
TARGET_UNIT=season .venv/bin/python src/run.py --to 4 --workers 14   # 56 seasonal models into results_seasons/ (about fifteen minutes)
.venv/bin/python src/seasons_vs_months.py                           # comparison tables and one figure per season-year
```

## Adding an appliance

Add a row to `config/clients.csv` and its meter series to `data/<family>/<client>/<client>.csv`, then run
the chain again. A new site also needs the calendar of its seasons in `SEASONS` (`src/config.py`); a new
family needs `FAMILY_NAMES`, `FAMILY_ORDER`, and `DISCONTINUOUS_FAMILIES` if its
duty cycle may be discontinuous.
