# The list of the appliances

`clients.csv` has one row per productive use of electricity (one meter). To add an appliance, add a row
and put its meter series in `data/<family>/<client>/<client>.csv`.

| Column | Meaning |
|---|---|
| `client` | code of the meter |
| `site` | mini-grid of the client; it sets the calendar of the seasons (`SEASONS` in `src/config.py`) |
| `family` | `cold_chain`, `grain_milling`, `poultry_incubation` or `tailoring` |
| `study_start` | first day of the study: commissioning of the site, or arrival of the appliance if later |
| `nameplate_W` | nameplate power from the field surveys, entered in RAMP; empty: the targets of this appliance (before `fleet_change`) are not calibrated |
| `nameplate_source` | where the nameplate comes from, written in the result files |
| `running_threshold_W` | running threshold set by hand for this client, for a new appliance with too few records (empty, the case of every client: computed by step 1.2 from the meter series of the client, Otsu's cut of the logarithm of the powers of its slots of constant state) |
| `running_groups` | 3 for a meter that would also carry loads outside the income-generating activity; the threshold is then the upper of Otsu's two cuts (three groups); empty: two groups. Empty for every client: each meter of the study is dedicated to the activity (field survey of February 2026), the lamps of the activity included |
| `active_from`, `active_to` | operating period of an appliance used part of the time; days outside it are out of service (empty: always) |
| `fleet_change` | date of a change of appliance behind the meter; days before and since form separate targets (empty: none) |
| `nameplate_since_W` | nameplate of the appliance since `fleet_change`; empty: those targets are not calibrated |

## Appliances added on 2026-11-24 and their particularities

Three appliances were added at the request of the thesis author; two remain (0158GBO was removed on 2026-11-27,
see below). Each one differs from the twelve others on one point, written here and in its `nameplate_source`:

| Client | Family | Particularity |
|---|---|---|
| 0245SAM | `cold_chain` | Two meters one after the other: SMRSD-04-00037C6C until 2026-02-28, then SMRSD-04-0002BF47. The O&M analysis of Samionta (p. 25) says that the freezer was moved home in October 2025 and that the meter stopped counting until its replacement: the days from 2025-10-14 to 2026-02-28 are not measured, although the freezer was used. The operator's list (PUE info, 09/2026) gives two fridges of 270 W; the meter shows one appliance (running power of 320 to 400 W, one day only above 480 W), so the nameplate of the O&M register (276 W) is kept. |
| 0243SAM | `tailoring` (new family) | Two machines behind one meter: an embroidery machine and a stone-setting machine. The O&M register gives 250 W and 1 800 W (max 2 800 W) on 2025-09-10, then 400 W and 300 W on 2025-10-09. The 15-min peaks of 1.5 to 2 kW fit only the stone-setting machine of 1 800 W, entered as the nameplate of one appliance. Running threshold computed like the others (8.4 W): it also counts the days when only the small loads of the meter run. |

Removed on 2026-11-27: 0158GBO (condiment mill). The study keeps only the meters dedicated to the income-generating
activity. Its meter is not confirmed as such: from 2025-12-01 its series came from the meter of 0163GBO, which the field
team (2026-10-27) describes as a household meter; the move of the mill to it is not recorded.

## Running thresholds

Every running threshold is computed by step 1.2 from the meter series of its client (Otsu's cut, two groups, or three with `running_groups`). The thresholds used in a run are written in `results/targets/running_thresholds.csv`.
