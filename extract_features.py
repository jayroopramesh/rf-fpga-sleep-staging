"""Per-epoch EEG features of `sleep_staging.csv`, as computed by the original 2022 extraction code.

Checked against the paper's feature table on one recording (WSC 10119, visit 1, 887 scored epochs): labels and
crossing counts identical, statistics within 3e-8 relative error (median 3e-13), non-linear features within 1e-12
except Higuchi FD (median 9e-4, max 4e-3; library version).

Pipeline:
  * channel C3-M2, zero-phase FIR high-pass at 1 Hz (MNE `raw.filter(1, None, fir_design='firwin')`, no low-pass),
    applied once to the whole recording at its native sampling rate (100 Hz, or 128 Hz for some recordings);
  * 30-s epochs aligned to the technician scoring (`User-Defined Stage` in the NSRR `.stg.txt` file);
  * unscored epochs (code 7) dropped; N3 and N4 merged (label 3); REM (code 5) -> label 4;
  * db4 wavelet decomposition to level 6; statistics of cA6, cD6, cD5, cD4 (column prefixes delta/theta/alpha/beta);
  * 11 non-linear measures from antropy (sf=100 as in the original code).

Column names are kept exactly as in the published table, but some of them do not mean what their names say:
  * `*_n5` holds the 95th percentile (the original column list dropped the 5th percentile);
  * `*_rms` holds the mean absolute value, mean(sqrt(x**2));
  * `*_entropy` is the Shannon entropy of the coefficient value counts, i.e. ln(number of coefficients), and
    `lempelziv` is constant, because the float signal is passed to `lziv_complexity`. Neither carries information.
  * `spectral_welch` is the normalized spectral entropy of the Welch power spectrum.
At 100 Hz the four bands cover about 0-0.78, 0.78-1.56, 1.56-3.1 and 3.1-6.25 Hz (x1.28 at 128 Hz).

Usage:
  python extract_features.py RECORDING.edf RECORDING.stg.txt WSC_ID WSC_VST > rows.csv
"""
import sys
from collections import Counter

import numpy as np
import pandas as pd
import pywt
import scipy.stats
import antropy as ant

BANDS = ['delta', 'theta', 'alpha', 'beta']                     # cA6, cD6, cD5, cD4
STATS = ['entropy', 'zerocrossing', 'meancrossing', 'n5', 'n25', 'n75', 'median', 'mean', 'std', 'var', 'rms']
NONLINEAR = ['lempelziv', 'spectral_welch', 'approxen', 'sampen', 'permen', 'petrosian',
             'hjorthmobility', 'hjorthcomplexity', 'dfa', 'katz', 'higuchi']
COLUMNS = [f'{b}_{s}' for b in BANDS for s in STATS] + NONLINEAR
STAGE = {0: 0, 1: 1, 2: 2, 3: 3, 4: 3, 5: 4}                    # stg code -> Stage_Label; 7 (unscored) dropped


def band_features(c):
    counts = Counter(c).most_common()
    entropy = scipy.stats.entropy([n / len(c) for _, n in counts])
    zc = len(np.nonzero(np.diff(c > 0))[0])
    mc = len(np.nonzero(np.diff(c > np.nanmean(c)))[0])
    return [entropy, zc, mc, np.nanpercentile(c, 95), np.nanpercentile(c, 25), np.nanpercentile(c, 75),
            np.nanpercentile(c, 50), np.nanmean(c), np.nanstd(c), np.nanvar(c), np.nanmean(np.sqrt(c ** 2))]


def nonlinear_features(x):
    mob, comp = ant.hjorth_params(x)
    return [ant.lziv_complexity(x, normalize=True), ant.spectral_entropy(x, sf=100, method='welch', normalize=True),
            ant.app_entropy(x), ant.sample_entropy(x), ant.perm_entropy(x, normalize=True), ant.petrosian_fd(x),
            mob, comp, ant.detrended_fluctuation(x), ant.katz_fd(x), ant.higuchi_fd(x)]


def epoch_features(x):
    """55 features of one 30-s epoch of the high-pass-filtered C3 signal (volts), in COLUMNS order."""
    f = []
    for c in pywt.wavedec(x, 'db4', level=6)[:4]:
        f += band_features(c)
    return f + nonlinear_features(x)


def recording_features(edf, stg, wsc_id, wsc_vst):
    import mne
    mne.set_log_level('ERROR')
    raw = mne.io.read_raw_edf(edf, preload=True)
    sf = int(raw.info['sfreq'])
    x = raw.filter(1, None, fir_design='firwin', picks=['C3_M2']).get_data(picks=['C3_M2'])[0]
    stages = pd.read_csv(stg, sep='\t')['User-Defined Stage'].values
    rows = []
    for i, s in enumerate(stages):
        seg = x[30 * i * sf:30 * (i + 1) * sf]
        if s not in STAGE or len(seg) < 30 * sf:
            continue
        rows.append(epoch_features(seg) + [sf, wsc_id, wsc_vst, STAGE[s]])
    return pd.DataFrame(rows, columns=COLUMNS + ['SFreq', 'wsc_id', 'wsc_vst', 'Stage_Label'])


if __name__ == '__main__':
    edf, stg, wid, vst = sys.argv[1:5]
    recording_features(edf, stg, int(wid), int(vst)).to_csv(sys.stdout, index=False)
