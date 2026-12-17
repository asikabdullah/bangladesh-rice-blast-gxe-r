# Bangladesh Rice Blast GxE Analysis (R)

Genotype-by-Environment (GxE) interaction and Blast Favorable Index (BFI) analysis for rice blast disease across 8 Agro-Ecological Zones (AEZ) / BRRI research stations in Bangladesh, implemented in R.

## Overview

- **Notebook:** [`bangladesh_rice_blast_gxe_r.ipynb`](bangladesh_rice_blast_gxe_r.ipynb)
- **Language:** R (Google Colab / Jupyter IRkernel)
- **Weather Data Source:** [Open-Meteo Archive API](https://open-meteo.com/) (daily mean/min temperature, relative humidity, precipitation for Boro season)
- **Stations Covered:**
  - Gazipur (BRRI HQ, AEZ-28 — Terrace)
  - Cumilla (BRRI RS, AEZ-19 — Floodplain)
  - Sunamganj (Haor, AEZ-21 — Haor)
  - Habiganj (BRRI RS, AEZ-20 — Haor Fringe)
  - Rangpur (BRRI RS, AEZ-03 — Floodplain)
  - Bogura (Barind, AEZ-25 — Barind)
  - Rajshahi (BRRI RS, AEZ-11 — Drought Prone)
  - Barishal (BRRI RS, AEZ-13 — Tidal Coastal)

## Key R Packages Used

- Data & API: `tidyverse`, `httr2`, `jsonlite`, `lubridate`
- Epidemiology & GxE / Mixed Models: `agricolae`, `epifitter`, `lme4`, `lmerTest`, `emmeans`, `multcomp`, `multcompView`, `metan`
- Spatial & Visualization: `patchwork`, `sf`, `rnaturalearth`, `rnaturalearthdata`, `ggrepel`

## Usage

Open `bangladesh_rice_blast_gxe_r.ipynb` in Google Colab (with R runtime) or a local Jupyter environment with `IRkernel` installed and run all cells.

## License

MIT License — see [LICENSE](LICENSE) for details.
