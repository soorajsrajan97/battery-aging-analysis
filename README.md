# Battery Aging Analysis

Analysis of lithium-ion cell aging from cyclic charge/discharge test data: capacity
fade, State of Health, Remaining Useful Life and an RUL prediction model, built on
the NASA Li-ion Battery Aging dataset.

![Capacity fade per cell](docs/capacity_fade.png)

## What it does

- Parses MATLAB `.mat` test files into per-cycle records (voltage, current,
  temperature, capacity).
- Builds one table of capacity per discharge cycle across all cells.
- Computes State of Health (capacity relative to the first cycle) and Remaining
  Useful Life against an end-of-life threshold.
- Plots capacity fade, SOH and RUL per cell, plus raw charge signals.
- Predicts RUL with a Random Forest trained on the capacity fade curve, validated
  leave-one-cell-out.

`BatteryAnalysis_main.ipynb` runs the whole chain and contains the resulting plots.
`Battery_visual.pdf` is a PDF rendering of them.

## Project structure

```
battery-aging-analysis/
├── Data/Raw/                     # NASA .mat test files, 4 cells (~56 MB)
├── docs/                         # Figures used in this README
├── README.txt                    # dataset description shipped with the NASA archive
├── BatteryAnalysis_main.ipynb    # Analysis notebook, start here
├── dataparsing.py                # .mat file -> per-cycle Python records
├── batteryData.py                # Capacity table, SOH, RUL, per-cycle signals
├── batteryPlots.py               # Plots
├── rul_model.py                  # RUL prediction and leave-one-cell-out validation
├── mat2csv_all_cycles.mlx        # MATLAB Live Script: alternative .mat -> CSV export
└── requirements.txt
```

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Data

The raw NASA test files are included in this repository (~56 MB, one file per cell), so the
notebook runs from a fresh clone without any download step. They are
data set **5, "Batteries"**, in the
[NASA Prognostics Center of Excellence Data Set Repository](https://www.nasa.gov/intelligent-systems-division/discovery-and-systems-health/pcoe/pcoe-data-set-repository/)
([direct download](https://phm-datasets.s3.amazonaws.com/NASA/5.+Battery+Data+Set.zip)),
redistributed here unchanged with attribution under the citation below. The cells used are:

```
Data/Raw/B0005.mat
Data/Raw/B0006.mat
Data/Raw/B0007.mat
Data/Raw/B0018.mat
```

Source citation, as requested by NASA for publications and projects using the repository:

> B. Saha and K. Goebel (2007). "Battery Data Set", NASA Prognostics Data Repository,
> NASA Ames Research Center, Moffett Field, CA.

BibTeX:

```bibtex
@misc{saha2007battery,
  author       = {Saha, Bhaskar and Goebel, Kai},
  title        = {Battery Data Set},
  howpublished = {NASA Prognostics Data Repository, NASA Ames Research Center, Moffett Field, CA},
  year         = {2007},
  url          = {https://www.nasa.gov/intelligent-systems-division/discovery-and-systems-health/pcoe/pcoe-data-set-repository/}
}
```

`README.txt` is the dataset description that ships with the archive. The test protocol in
short: charge at 1.5 A constant current to 4.2 V, then constant voltage until the current
falls to 20 mA; discharge at 2 A; EIS sweep from 0.1 Hz to 5 kHz; room temperature. The cells
were not treated identically — the discharge cut-off is 2.7 V, 2.5 V, 2.2 V and 2.5 V for
B0005, B0006, B0007 and B0018, so some of the difference between cells is the protocol and not
the aging.

The loader expects the NASA layout: one top-level struct per file with a `cycle`
array, each cycle carrying a `type` and a `data` struct. `mat2csv_all_cycles.mlx`
exports the same data to CSV if you prefer to work in a BI tool.

### End of life

The archive was stopped at 1.4 Ah, a 30 % fade from the 2 Ah rating. Normalised to each cell's
first measured capacity that is between 68 % and 75 % SOH — not a single number — and B0007 only
just touches 1.4 Ah, so under the archive's own criterion it would have no end of life at all.

This analysis therefore uses one relative threshold, **80 % SOH**, the conventional early-warning
point in RUL studies, and flags every cell before it fails. Pass a different `eol_threshold` to
`batteryData.add_rul` if you need the archive's absolute criterion.

## Usage

```bash
jupyter notebook BatteryAnalysis_main.ipynb
```

Or from Python:

```python
import dataparsing, batteryData, batteryPlots

batteries = {'B0005': dataparsing.load_mat_file('Data/Raw/B0005.mat')}

capacity = batteryData.add_soh(batteryData.getAllBatteryCapacities(batteries))
capacity = batteryData.add_rul(capacity, eol_threshold=80.0)   # SOH is in percent

batteryPlots.degradation_capacity_plot(capacity, 'SOH', 'Cycle Number',
                                       'State of Health (%)', 'SOH over Cycles')
```

`batteryData.getChargeValues(...)` and `getDischargeValues(...)` return the measured
signals of a single cycle as a DataFrame, one row per sample.

## RUL model

`rul_model.cross_validate` trains a `RandomForestRegressor` on two features: SOH and the
capacity change over the last 5 cycles. That is the physics of the problem — remaining life is
the headroom to the threshold divided by the fade rate — and unlike raw capacity or cycle
number, both look the same on a fresh cell and an aged one, so they carry over to a cell the
model has never seen. It returns per-cell MAE/RMSE in cycles and the predictions.

With end of life at 80 % SOH the four cells reach it after 61 (B0006), 75 (B0018), 101 (B0005)
and 124 (B0007) discharge cycles. Leave-one-cell-out, the model predicts RUL with **10–19
cycles MAE per cell (12.7 on average)**.

![Predicted against true RUL for the held-out cells](docs/rul_prediction.png)

The scatter shows what the MAE hides: B0007 (green) is systematically under-predicted. It lives
124 cycles and no training cell gets past 101, and a Random Forest cannot extrapolate beyond the
target values it has seen. Every other point sits close to the diagonal.

Validation is leave-one-cell-out, not a random split: a random split would train and test on
the same cell's neighbouring cycles and report an optimistic error. The cells in this dataset
share one aging mechanism at 24 °C, so the numbers describe this test bench, not batteries in
general.

## Limitations

- Four cells, one chemistry, one ambient temperature: no claim about other cells.
- The cells were cycled with different discharge cut-off voltages (2.7/2.5/2.2/2.5 V), so
  part of the spread between cells is the test protocol, not the aging.
- Capacity is read from the recorded `Capacity` field; the signals are stored but
  coulomb counting is not implemented.
- RUL is clipped at 0 past end of life; a cell that never reaches the threshold gets `NaN`
  instead of a made-up number.
- The model is a baseline, not a production estimator.

## License

MIT, see [LICENSE](LICENSE).

Battery data: B. Saha and K. Goebel (2007), "Battery Data Set", NASA Prognostics Data
Repository, NASA Ames Research Center — see [Data](#data).
