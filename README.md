# Optimization of Vehicle Collection and Redistribution in Shared Micro-Mobility Fleets

**Module:** EEN1095 — Final Year Project, Dublin City University  
**Author:** Sudharshan Venkatesan (A00053759)  
**Supervisor:** Dr. Mingming Liu  


## Overview

This project designs, implements, and evaluates a Python-based bike redistribution optimisation system applied to the NYC CitiBike network (January 2026). The system processes 5.7 million trip records across 2,188 stations, identifies peak-hour supply and demand imbalances, and applies four redistribution methods to compute optimal or near-optimal bike transfer assignments.

**Research question:** Can an optimisation-based approach substantially outperform simple heuristics for bike redistribution at real-world network scale?

**Answer:** Yes — the MILP Min-Distance model achieves the same station coverage as the greedy baseline while using 75% less total transport distance.

---

## Results

| Method | Stations Served | Coverage | Bikes Moved | Total Distance | Solve Time |
|---|---|---|---|---|---|
| Greedy Baseline | 506 / 744 | 68.0% | 20,406 | 12,118 km | < 1 sec |
| Nearest-Neighbour | 599 / 744 | 80.5% | 26,844 | 16,821 km | < 5 sec |
| MILP Min-Distance | 506 / 744 | 68.0% | 8,372 | 3,014 km | ~5 sec |
| MILP Max-Coverage | 744 / 744 | 100.0% | 30,817 | 65,152 km | ~2 sec |

**Key finding:** MILP Min-Distance saves 9,104 km (−75.1%) compared to greedy while serving the same stations — equivalent to ~364 fewer vehicle-hours per redistribution cycle.

---

## Prerequisites

### Python
Python 3.10 or later is required.

### Required packages
```bash
pip install -r requirements.txt
```

Or install manually:
```bash
pip install pandas numpy scipy pyomo plotly dash
```

### Gurobi solver (required for MILP notebooks)
The MILP models require Gurobi 10 with an academic licence.

1. Register at https://www.gurobi.com/academia/academic-program-and-licenses/
2. Download and install Gurobi 10
3. Activate your academic licence: `gurobi_cl --verify`

> If you only want to explore results, the precomputed output CSVs are already in the Results folder and the dashboard will run without Gurobi.

---

## Dataset

Download the CitiBike trip data for January 2026 from the public S3 bucket:

```
https://s3.amazonaws.com/tripdata/JC-202601-citibike-tripdata.csv.zip
```

Or visit: https://citibikenyc.com/system-data

After downloading, place the CSV file in the `Data/` folder at the root of the repository. The cleaning notebook (`02 data_cleaning.ipynb`) will handle filtering and output a cleaned file ready for downstream steps.

---

## How to Run

Run the notebooks in the `notebooks/` folder **in order**:

| Step | Notebook | What it does |
|---|---|---|
| 1 | `01 data_exploration.ipynb` | Load raw CitiBike data and explore structure |
| 2 | `02 data_cleaning.ipynb` | Clean and filter data (5.9M → 5.7M records) |
| 3 | `03 advanced_eda.ipynb` | Exploratory data analysis — trip volume by hour, heatmaps, top stations |
| 4 | `04 demand_estimation.ipynb` | Classify stations (surplus / deficit / balanced), apply battery concern flag |
| 5 | `05 greedy baseline.ipynb` | Run greedy baseline algorithm |
| 6 | `Nearest_neighbour.ipynb` | Run nearest-neighbour heuristic |
| 7 | `06 optimization model.ipynb` | Run MILP Min-Distance and MILP Max-Coverage models (requires Gurobi) |
| 8 | `07_results_analysis.ipynb` | Analyse and compare results across all four methods |

Each notebook saves its output as a CSV in the `Results/` folder, which the next step reads.

### Launch the dashboard

```bash
cd "Fleet Redistribution"
python dashboard_app.py
```

Then open http://127.0.0.1:8050 in your browser.

The dashboard has two tabs:
- **Station Map** — all 2,188 stations colour-coded by status, with MILP assignment overlays
- **MILP vs Greedy** — interactive bar charts and distance distribution comparison

---

## Project Structure

```
EEN1095ProjectRepo/
│
├── notebooks/
│   ├── 01 data_exploration.ipynb       # Data loading and structure exploration
│   ├── 02 data_cleaning.ipynb          # Data cleaning and quality filtering
│   ├── 03 advanced_eda.ipynb           # Exploratory data analysis and visualisation
│   ├── 04 demand_estimation.ipynb      # Station classification + battery concern flag
│   ├── 05 greedy baseline.ipynb        # Greedy baseline algorithm
│   ├── Nearest_neighbour.ipynb         # Nearest-neighbour heuristic
│   ├── 06 optimization model.ipynb     # MILP Min-Distance and Max-Coverage (Gurobi)
│   └── 07_results_analysis.ipynb       # Results analysis and comparison
│
├── Fleet Redistribution/
│   ├── dashboard_app.py                # Plotly Dash interactive dashboard
│   ├── station_flow_data.csv           # Station-level supply/demand data (2,188 stations)
│   ├── milp_results_distance.csv       # MILP Run 1 assignment output (8,372 transfers)
│   ├── milp_results_coverage.csv       # MILP Run 2 assignment output (30,817 transfers)
│   ├── milp_summary.csv                # Summary metrics for both MILP runs
│   └── greedy_assignments.csv          # Greedy baseline assignment output
│
├── Results/
│   ├── analysis_summary.csv            # Final metrics for all four methods
│   └── [figures]                       # Output charts and maps
│
└── Repository/
    └── [weekly log documents]          # EEN1095 weekly GenAI, Git, Literature, Progress logs
```

---

## Key Technical Details

- **Distance calculation:** Haversine formula over GPS coordinates
- **3 km filter:** Reduces variable count from 600,408 → ~30,000 pairs (95% reduction), making MILP tractable
- **Battery concern flag:** 19 stations (0.87%) excluded from surplus pool based on estimated e-bike energy consumption (Ding et al., 2024)
- **MILP solver:** Gurobi 10 via Pyomo ConcreteModel; MIPGap = 0.01%
- **Peak hours targeted:** 07:00–09:00 and 17:00–19:00 (highest net flow imbalance)

---

## References

1. T. Raviv, M. Tzur, and I. A. Forma, "Static repositioning in a bike-sharing system: models and solution approaches," *EURO Journal on Transportation and Logistics*, vol. 2, no. 3, pp. 187–229, 2013.

2. J. Schuijbroek, R. C. Hampshire, and W.-J. van Hoeve, "Inventory rebalancing and vehicle routing in bike sharing systems," *European Journal of Operational Research*, vol. 257, no. 3, pp. 992–1004, 2017.

3. S. Shaheen, A. Cohen, and I. Zohdy, "Shared Mobility: Current Practices and Guiding Principles," FHWA-HOP-16-022, Federal Highway Administration, 2016.

4. Y. Ding et al., "Data-driven Energy Consumption Modelling for Electric Micromobility using an OBD approach," 2024.

5. W. E. Hart et al., *Pyomo — Optimization Modeling in Python*, 2nd ed. Cham, Switzerland: Springer, 2017.

---

## Acknowledgements

Thanks to Dr. Mingming Liu for supervision and guidance throughout the project, and to Dublin City University for providing access to the Gurobi academic licence.
