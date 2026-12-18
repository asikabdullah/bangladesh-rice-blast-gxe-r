# Bangladesh Rice Blast GxE Analysis (R & Streamlit)

Genotype-by-Environment (GxE) interaction and Blast Favorable Index (BFI) analysis for rice blast disease across 8 Agro-Ecological Zones (AEZ) / BRRI research stations in Bangladesh, implemented in R and deployed as an interactive Streamlit dashboard.

🌐 **Live Interactive Dashboard:** https://bangladesh-rice-blast.streamlit.app/

## Overview

- **Notebook:** [`bangladesh_rice_blast_gxe_r.ipynb`](bangladesh_rice_blast_gxe_r.ipynb)
- **Streamlit App:** [`app.py`](app.py) (`requirements.txt` included)
- **Language:** R (Google Colab / Jupyter IRkernel) & Python (Streamlit + Plotly)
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

## Figures

### 1. Boro Rice Blast Disease Progress Across 8 Bangladesh AEZs
![Disease Progress](figures/fig1_cell3.png)

### 2. GGE Biplot: Which-Won-Where & Mean vs. Stability (Boro Grain Yield)
![GGE Biplot](figures/fig2_cell5.png)

### 3. Bangladesh Multi-AEZ Boro Rice Blast Pressure & Top Varieties
![Bangladesh AEZ Map](figures/fig3_cell5.png)

## License

MIT License — see [LICENSE](LICENSE) for details.
