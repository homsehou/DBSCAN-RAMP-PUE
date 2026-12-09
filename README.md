# Travaux - PUE_Benin

Work on productive uses of electricity (PUE) on two rural solar mini-grids in Benin, Samionta and Gbowele:
load models, thermal models of appliances and profitability. One folder per work, each with its own code, data,
results and README, and each run on its own.

| Folder | Content |
|---|---|
| [`DBSCAN-RAMP-PUE/`](DBSCAN-RAMP-PUE) | monthly and seasonal RAMP load models of 14 productive uses, calibrated on their 15-minute meter data |
| [`Modele-thermique-RC/`](Modele-thermique-RC) | grey-box thermal (RC) models of appliances: vertical freezer (2R2C), poultry incubator to come |
| [`Module-rentabilite-PUE/`](Module-rentabilite-PUE) | monthly cash flows of eight productive uses, with the energy of the RAMP models of `DBSCAN-RAMP-PUE/` |

Versions: tag `v1.0` for `DBSCAN-RAMP-PUE` alone (29/11/2026); tag `v1.1` for the three works gathered in this
repository, with unchanged code, data and results.

Licence: European Union Public Licence v1.2 (EUPL-1.2) for `Modele-thermique-RC/` and `Module-rentabilite-PUE/`,
see the `LICENSE` file of each folder.
