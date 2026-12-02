"""Display names for feature columns. CSV/JSON keys stay as recorded; only plots and tables use these.
At 100 Hz the db4 level-6 bands are CA6 0-0.78, CD6 0.78-1.56, CD5 1.56-3.1, CD4 3.1-6.25 Hz.
In the recorded CSV, '*_n5' holds the 95th percentile and '*_rms' the mean absolute value."""
BAND = {'delta': 'CA6', 'theta': 'CD6', 'alpha': 'CD5', 'beta': 'CD4'}
STAT = {'n5': 'p95', 'n25': 'p25', 'n75': 'p75', 'rms': 'MAV'}
OTHER = {'spectral_welch': 'spectral_entropy'}  # antropy spectral_entropy(method='welch')


def disp(f):
    b, _, s = f.partition('_')
    return f'{BAND[b]}_{STAT.get(s, s)}' if b in BAND else OTHER.get(f, f)
