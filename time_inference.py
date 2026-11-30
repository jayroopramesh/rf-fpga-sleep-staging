"""Software timing baselines for R1.4: per-epoch feature extraction and RF inference on this host.

Feature extraction is re-implemented with PyWavelets + antropy + SciPy (the original extraction script was not
retained). It computes the same feature families as the paper (db4 6-level DWT sub-band statistics + 11 non-linear
measures) on a 30-s, 100-Hz signal (3,000 samples). Timings are medians over repeated single-epoch calls.
"""
import os, time, json, pickle, platform, subprocess
os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")
import numpy as np, pywt, antropy as ant
from scipy.signal import welch

FS, N = 100, 3000
OUT = os.environ.get('RERUN_OUT', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'results'))


def band_stats(c):
    z = np.sum(np.diff(np.signbit(c)) != 0)
    m = np.sum(np.diff(np.signbit(c - c.mean())) != 0)
    p = np.abs(c) ** 2; p = p / p.sum()
    ent = -np.sum(p * np.log2(p + 1e-12))
    return [ent, z, m, *np.percentile(c, [5, 25, 75]), np.median(c), c.mean(), c.std(), c.var(), np.sqrt(np.mean(c ** 2))]


def extract(x):
    coeffs = pywt.wavedec(x, 'db4', level=6)          # [cA6, cD6, cD5, cD4, ...] -> delta, theta, alpha, beta
    f = []
    for c in coeffs[:4]:
        f += band_stats(c)
    _, pxx = welch(x, FS, nperseg=256)
    mob, comp = ant.hjorth_params(x)
    f += [ant.lziv_complexity(x > np.median(x), normalize=True), pxx.sum(), ant.app_entropy(x), ant.sample_entropy(x),
          ant.perm_entropy(x, normalize=True), ant.petrosian_fd(x), mob, comp, ant.detrended_fluctuation(x),
          ant.katz_fd(x), ant.higuchi_fd(x)]
    return np.array(f)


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
    res['feature_extraction_s'] = median_time(lambda: extract(x), 200)
    res['n_features_extracted'] = int(len(extract(x)))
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
    fpga_period = 1 / 114.92e6
    res['fpga_period_s'] = fpga_period
    for k in [k for k in res if k.endswith('_single_predict_s')]:
        res[k.replace('_single_predict_s', '_speedup_vs_fpga_single')] = res[k][0] / fpga_period
    json.dump(res, open(os.path.join(OUT, 'timing.json'), 'w'), indent=1)
    print(json.dumps(res, indent=1))


if __name__ == '__main__':
    main()
