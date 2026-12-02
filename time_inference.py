"""Software timing baselines for R1.4: per-epoch feature extraction and RF inference on this host.

Feature extraction uses `extract_features.epoch_features`, the original 2022 feature code (checked against the
paper's feature table). It is timed on one 30-s, 100-Hz epoch (3,000 samples) of an EEG-like test signal. The 1-Hz
high-pass filter runs once per recording, so it is timed separately on an 8-h recording and reported per epoch.
Timings are medians over repeated calls.
"""
import os, time, json, pickle, platform, subprocess
os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")
import numpy as np
from extract_features import epoch_features

FS, N = 100, 3000
OUT = os.environ.get('RERUN_OUT', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'results'))


def median_time(fn, reps):
    fn()  # warm-up (numba JIT, caches)
    t = []
    for _ in range(reps):
        s = time.perf_counter(); fn(); t.append(time.perf_counter() - s)
    return float(np.median(t)), float(np.percentile(t, 95))


def main():
    rng = np.random.default_rng(0)
    x = np.cumsum(rng.standard_normal(N)) * 0.1 + rng.standard_normal(N)   # EEG-like 1/f-ish test signal
    res = {'host': platform.processor() or platform.machine(),
           'cpu': subprocess.run(['sysctl', '-n', 'machdep.cpu.brand_string'], capture_output=True, text=True).stdout.strip(),
           'python': platform.python_version()}
    res['feature_extraction_s'] = median_time(lambda: epoch_features(x), 200)
    res['n_features_extracted'] = int(len(epoch_features(x)))
    import mne
    night = np.cumsum(rng.standard_normal(8 * 3600 * FS)) * 1e-7
    t_filt = median_time(lambda: mne.filter.filter_data(night, FS, 1, None, fir_design='firwin', verbose=False), 5)
    res['highpass_per_epoch_s'] = [t / (8 * 120) for t in t_filt]
    for name in ('rf_hw', 'rf_full'):
        path = os.path.join(OUT, f'5class_{name}_fold0_model.pkl')
        if not os.path.exists(path):
            continue
        d = pickle.load(open(path, 'rb'))
        m = d['model']; m.set_params(n_jobs=1)
        v = rng.standard_normal((1, len(d['feats']))).astype(np.float32)
        res[f'{name}_single_predict_s'] = median_time(lambda: m.predict(v), 500)
        B = rng.standard_normal((100_000, len(d['feats']))).astype(np.float32)
        s = time.perf_counter(); m.predict(B); res[f'{name}_batch_per_epoch_s'] = (time.perf_counter() - s) / len(B)
        # pure tree traversal (no sklearn overhead): decision_path-free manual walk over the 10 trees
        trees = [(e.tree_.children_left, e.tree_.children_right, e.tree_.feature, e.tree_.threshold) for e in m.estimators_]
        def walk():
            for l, r, f, t in trees:
                n = 0
                while l[n] != -1:
                    n = l[n] if v[0, f[n]] <= t[n] else r[n]
        res[f'{name}_python_walk_s'] = median_time(walk, 2000)
    json.dump(res, open(os.path.join(OUT, 'timing.json'), 'w'), indent=1)
    print(json.dumps(res, indent=1))


if __name__ == '__main__':
    main()
