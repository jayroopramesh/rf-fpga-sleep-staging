# Interpretable Random Forest FPGA Accelerator for Single-Channel EEG Sleep Staging

Code accompanying *"An Interpretable Random Forest FPGA Accelerator for Single-Channel EEG Sleep Staging in a Sleep-Disordered Cohort"* (J. Ramesh, A. Sagahyroon, F. Aloul; IEEE Access, under review).

## Contents

| Path | What it does |
|---|---|
| `extract_features.py` | Builds the per-epoch feature table from an NSRR WSC recording (EDF + `.stg.txt`): C3-M2, 1-Hz zero-phase FIR high-pass, 30-s epochs, db4 level-6 sub-band statistics and 11 non-linear measures. This is the original 2022 feature code, checked against the paper's table on one recording. |
| `rerun_staging.py` | Subject-level 5-fold `StratifiedGroupKFold` evaluation (grouped by participant). Feature ranking runs inside each training fold. Covers the full RF, the hardware RF (10 trees, depth 9), class-weighted variants, six baseline classifiers, and the original-protocol comparison. Outputs mean ± SD and participant-bootstrap 95% CIs. Results are cached in `results/cache` (resumable). |
| `analyze.py` | Tables (`results/tables.md`), confusion matrices, and hard-majority-vote metrics for the hardware RF (`results/hw_hardvote.json`). |
| `make_tex_tables.py`, `make_paper_figs.py`, `make_importance.py`, `make_diagrams.py`, `labels.py` | LaTeX table rows and the manuscript figures; `labels.py` maps the table's column names to the names used in the paper. |
| `cohort_stats.py` | Cohort statistics (participants, recordings, AHI distribution). |
| `time_inference.py` | Software timing baselines: per-epoch feature extraction (`extract_features.py`), the high-pass filter per epoch, and RF inference. |
| `export_and_sim.py` | Exports the hardware RF to the FPGA node-ROM format (`rtl/mif`). Verifies the RTL in Icarus Verilog against a bit-accurate software model on held-out epochs. |
| `wave_sim.py` | Waveform figure of the RTL simulation. |
| `rtl/` | Verilog design (Intel Cyclone IV E EP4CE115F29C7, Quartus Prime 18.0 Lite), timing constraints, a behavioural ROM model for simulation (`Memory_sim.v`), and the node-ROM images of the published model (`rtl/mif`). Intel-generated IP is not included: generate the `Memory` ROM (RAM: 1-PORT, ports as in `Memory_sim.v`) and the `SRAM` controller in Quartus Prime. |
| `results/` | Aggregate results and figures reported in the paper. No participant-level data is included. |

## Data

The study uses the Wisconsin Sleep Cohort, available from the National Sleep Research Resource (https://sleepdata.org/datasets/wsc) under a data-use agreement. The epoch-level feature table (`sleep_staging.csv`) is derived from those recordings, so it is **not** distributed here. To reproduce the results:

1. Obtain WSC access from NSRR.
2. Build `data/sleep_staging.csv` with `extract_features.py` (one call per recording, rows appended). Each row is one scored 30-s C3 epoch with `wsc_id`, `wsc_vst`, `Stage_Label` (0 W, 1 N1, 2 N2, 3 N3+N4, 4 REM) and the 55 EEG features listed in `rerun_staging.py` (`POOL`).

   The column names follow the original table. Columns `*_n5` hold the 95th percentile and `*_rms` the mean absolute value; `*_entropy` (the logarithm of the number of coefficients) and `lempelziv` (constant) carry no information; `spectral_welch` is the normalized Welch spectral entropy. The prefixes `delta`, `theta`, `alpha` and `beta` denote the cA6, cD6, cD5 and cD4 coefficients, which at 100 Hz cover about 0–0.78, 0.78–1.56, 1.56–3.1 and 3.1–6.25 Hz.
3. Alternatively, point `P12_CSV` at an existing copy: `export P12_CSV=/path/to/sleep_staging.csv`.

## Reproduce

```bash
python -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python rerun_staging.py          # ~1 h on an 18-core laptop; --quick for a 120-participant smoke test
.venv/bin/python analyze.py && .venv/bin/python make_paper_figs.py && .venv/bin/python make_importance.py
.venv/bin/python cohort_stats.py && .venv/bin/python time_inference.py
.venv/bin/python export_and_sim.py results rf_hw   # needs Docker (Debian + Icarus Verilog are pulled automatically)
.venv/bin/python wave_sim.py
```

On macOS, XGBoost and LightGBM need an OpenMP runtime (`brew install libomp`).

## Hardware notes

- Node word (64 bit): bit 63 = leaf flag. Internal nodes use bits 62–58 for the feature index and bits 57–0 for the threshold; leaves use bits 62–60 for the class (1–5).
- Features are encoded as 58-bit unsigned fixed point with 28 fractional bits. A +2^29 offset is added to features and thresholds so that negative values (for example sub-band means) compare correctly under the unsigned comparator.
- Trees are completed to 10 levels (1,023 nodes) by replicating leaves. The output appears 11 clock cycles after an epoch is captured by the input register.
- Static timing analysis of the post-fit netlist (Quartus Prime 18.0 Lite, slow 1200 mV 85 °C model): the classifier core reaches 14.02 MHz (71.3 ns per epoch) and the input clock 114.92 MHz.

## License

MIT (see `LICENSE`).
