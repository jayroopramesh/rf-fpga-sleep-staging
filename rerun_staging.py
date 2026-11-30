"""Subject-level re-evaluation of the RF sleep stager (IEEE Access resubmission, Access-2026-34343).

Protocol
  * 5-fold StratifiedGroupKFold grouped by participant (wsc_id): all visits of a participant stay in one fold.
  * Feature ranking is done INSIDE each training fold against the task's stage label:
    ExtraTrees importance + mutual information (mean rank), greedy removal of |Pearson r| > 0.95, top-K kept.
  * Full RF: small grid (max_depth, class_weight) tuned on an inner participant-grouped split of the training fold.
  * Hardware RF: 10 trees, depth 9, entropy (fixed by the FPGA budget); plus a class-weighted variant.
  * Five-class only: baselines (LR, kNN, linear SVM, decision tree, XGBoost, LightGBM) and two "legacy" conditions
    reproducing the original submission (fixed AHI-ranked feature list; epoch-level and grouped CV).
  * Metrics per fold (mean +/- SD) and participant-level bootstrap 95% CIs on pooled out-of-fold predictions.

Usage:  .venv/bin/python rerun_staging.py            (all)
        .venv/bin/python rerun_staging.py --quick    (5% subsample smoke test)
Results are cached per (task, model, fold) in results/cache, so the script can be interrupted and resumed.
"""
import argparse, json, os, time, pickle
os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")  # xgboost/lightgbm reuse sklearn's bundled libomp
import numpy as np, pandas as pd
from sklearn.model_selection import StratifiedGroupKFold, GroupShuffleSplit, StratifiedKFold
from sklearn.ensemble import RandomForestClassifier, ExtraTreesClassifier
from sklearn.feature_selection import mutual_info_classif
from sklearn.linear_model import LogisticRegression
from sklearn.neighbors import KNeighborsClassifier
from sklearn.svm import LinearSVC
from sklearn.tree import DecisionTreeClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import (accuracy_score, balanced_accuracy_score, f1_score, cohen_kappa_score,
                             precision_recall_fscore_support, roc_auc_score, confusion_matrix)
from xgboost import XGBClassifier
from lightgbm import LGBMClassifier

CSV = os.environ.get('P12_CSV', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'sleep_staging.csv'))
SEED, K_FEAT, N_BOOT = 42, 24, 1000
BANDS = ['delta', 'theta', 'alpha', 'beta']
STATS = ['entropy', 'zerocrossing', 'meancrossing', 'n5', 'n25', 'n75', 'median', 'mean', 'std', 'var', 'rms']
NONLIN = ['lempelziv', 'spectral_welch', 'approxen', 'sampen', 'permen', 'petrosian',
          'hjorthmobility', 'hjorthcomplexity', 'dfa', 'katz', 'higuchi']
POOL = [f'{b}_{s}' for b in BANDS for s in STATS] + NONLIN
# Feature list hard-coded in the original submission (E5-FPGA/todaysmeetingfiles/test.py), duplicates removed.
LEGACY = list(dict.fromkeys(['higuchi', 'hjorthcomplexity', 'permen', 'beta_meancrossing', 'beta_zerocrossing',
    'petrosian', 'sampen', 'dfa', 'katz', 'spectral_welch', 'alpha_n75', 'alpha_n25', 'beta_n75', 'approxen',
    'hjorthmobility', 'beta_n25', 'delta_zerocrossing', 'delta_n25', 'alpha_zerocrossing', 'delta_n75',
    'alpha_meancrossing', 'theta_n75', 'beta_n75', 'beta_n5']))
TASKS = {  # label maps from the 5-class Stage_Label (0 W, 1 N1, 2 N2, 3 N3+N4, 4 REM)
    '2class': (np.array([0, 1, 1, 1, 1]), ['Wake', 'Sleep']),
    '3class': (np.array([0, 1, 1, 1, 2]), ['Wake', 'NREM', 'REM']),
    '5class': (np.arange(5), ['Wake', 'N1', 'N2', 'N3+N4', 'REM']),
}
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'results')
os.makedirs(os.path.join(OUT, 'cache'), exist_ok=True)
NJ = -1


def log(*a):
    print(time.strftime('%H:%M:%S'), *a, flush=True)


def stratified_sub(y, n, rng):
    """Index subsample of size <= n, preserving class proportions."""
    if len(y) <= n:
        return np.arange(len(y))
    idx = [rng.choice(np.flatnonzero(y == c), max(1, int(round(n * np.mean(y == c)))), replace=False)
           for c in np.unique(y)]
    return np.sort(np.concatenate(idx))


def rank_features(X, y, rng, n_sub=200_000):
    """Fold-internal ranking vs stage label: mean rank of ExtraTrees importance and MI, then collinearity filter."""
    s = stratified_sub(y, n_sub, rng)
    Xs, ys = X[s], y[s]
    et = ExtraTreesClassifier(n_estimators=100, max_depth=20, n_jobs=NJ, random_state=SEED).fit(Xs, ys)
    mi = mutual_info_classif(Xs[:50_000], ys[:50_000], random_state=SEED)
    score = pd.Series(et.feature_importances_).rank(ascending=False) + pd.Series(mi).rank(ascending=False)
    order = np.argsort(score.values)
    corr = np.abs(np.corrcoef(Xs, rowvar=False))
    keep = []
    for j in order:
        if all(corr[j, k] <= 0.95 for k in keep):
            keep.append(j)
        if len(keep) == K_FEAT:
            break
    return keep, et.feature_importances_, mi


def models(task, y_tr):
    """Model factories. 'rf_full' is tuned separately."""
    m = {
        'rf_hw': lambda: RandomForestClassifier(10, max_depth=9, criterion='entropy', n_jobs=NJ, random_state=SEED),
        'rf_hw_cw': lambda: RandomForestClassifier(10, max_depth=9, criterion='entropy', class_weight='balanced_subsample',
                                                   n_jobs=NJ, random_state=SEED),
    }
    if task == '5class':
        m.update({
            'dt': lambda: DecisionTreeClassifier(max_depth=20, min_samples_leaf=20, random_state=SEED),
            'lr': lambda: make_pipeline(StandardScaler(), LogisticRegression(max_iter=300)),
            'svm_lin': lambda: make_pipeline(StandardScaler(), LinearSVC(C=0.1, dual=False)),
            'knn': lambda: make_pipeline(StandardScaler(), KNeighborsClassifier(25, n_jobs=NJ)),
            'xgb': lambda: XGBClassifier(n_estimators=300, max_depth=8, learning_rate=0.1, tree_method='hist',
                                         n_jobs=18, random_state=SEED),
            'lgbm': lambda: LGBMClassifier(n_estimators=300, num_leaves=127, learning_rate=0.1, n_jobs=18,
                                           random_state=SEED, verbose=-1),
            # class-weighted variants (like-for-like comparison with the class-weighted full RF)
            'dt_cw': lambda: DecisionTreeClassifier(max_depth=20, min_samples_leaf=20, class_weight='balanced', random_state=SEED),
            'lr_cw': lambda: make_pipeline(StandardScaler(), LogisticRegression(max_iter=300, class_weight='balanced')),
            'svm_lin_cw': lambda: make_pipeline(StandardScaler(), LinearSVC(C=0.1, dual=False, class_weight='balanced')),
            'xgb_cw': lambda: XGBClassifier(n_estimators=300, max_depth=8, learning_rate=0.1, tree_method='hist',
                                            n_jobs=18, random_state=SEED),
            'lgbm_cw': lambda: LGBMClassifier(n_estimators=300, num_leaves=127, learning_rate=0.1, n_jobs=18,
                                              class_weight='balanced', random_state=SEED, verbose=-1),
        })
    return m


# training-set caps for estimators that scale badly (documented in the paper)
TRAIN_CAP = {'svm_lin': 300_000, 'knn': 200_000, 'lr': 500_000, 'svm_lin_cw': 300_000, 'lr_cw': 500_000}


def tune_rf(X, y, g, rng):
    """Inner participant-grouped 80/20 split of the training fold (on a subsample) -> best (max_depth, class_weight)."""
    tr, va = next(GroupShuffleSplit(1, test_size=0.2, random_state=SEED).split(X, y, g))
    s = tr[stratified_sub(y[tr], 400_000, rng)]
    best, grid = None, []
    for depth in (20, 30, 40):
        for cw in (None, 'balanced_subsample'):
            m = RandomForestClassifier(75, max_depth=depth, class_weight=cw, n_jobs=NJ, random_state=SEED).fit(X[s], y[s])
            f = f1_score(y[va], m.predict(X[va]), average='macro')
            grid.append({'max_depth': depth, 'class_weight': cw, 'inner_macro_f1': round(f, 4)})
            if best is None or f > best[0]:
                best = (f, depth, cw)
    return {'max_depth': best[1], 'class_weight': best[2]}, grid


def scores(y, p, proba, nclass):
    pr, rc, f1, sup = precision_recall_fscore_support(y, p, labels=range(nclass), zero_division=0)
    out = {'accuracy': accuracy_score(y, p), 'balanced_accuracy': balanced_accuracy_score(y, p),
           'macro_f1': f1_score(y, p, average='macro'), 'kappa': cohen_kappa_score(y, p),
           'precision': pr.tolist(), 'recall': rc.tolist(), 'f1': f1.tolist(), 'support': sup.tolist(),
           'cm': confusion_matrix(y, p, labels=range(nclass)).tolist()}
    if proba is not None:
        out['auc'] = ([roc_auc_score(y, proba[:, 1])] * 2 if nclass == 2 else
                      [roc_auc_score(y == c, proba[:, c]) for c in range(nclass)])
    return out


def run_fold(task, name, X, y, g, tr, te, feats, rng):
    key = os.path.join(OUT, 'cache', f'{task}_{name}_{run_fold.fold}.pkl')
    if os.path.exists(key):
        return pickle.load(open(key, 'rb'))
    t0 = time.time()
    extra = {}
    Xtr, Xte = X[tr][:, feats], X[te][:, feats]
    ytr = y[tr]
    if name == 'rf_full_nocw':  # unweighted full RF (same depth as the tuned model) to separate pruning from class weighting
        extra = {'params': {'max_depth': 20, 'class_weight': None}}
        m = RandomForestClassifier(75, max_depth=20, n_jobs=NJ, random_state=SEED)
    elif name.startswith('rf_full'):
        params, grid = tune_rf(Xtr, ytr, g[tr], rng)
        extra = {'params': params, 'grid': grid}
        m = RandomForestClassifier(75, **params, n_jobs=NJ, random_state=SEED)
    else:
        m = models(task, ytr)[name.replace('_legacy_epoch', '').replace('_legacy_grouped', '')]()
    if name in TRAIN_CAP:
        s = stratified_sub(ytr, TRAIN_CAP[name], rng)
        Xtr, ytr = Xtr[s], ytr[s]
    if name == 'xgb_cw':
        from sklearn.utils.class_weight import compute_sample_weight
        m.fit(Xtr, ytr, sample_weight=compute_sample_weight('balanced', ytr))
    else:
        m.fit(Xtr, ytr)
    p = m.predict(Xte)
    if hasattr(m, 'predict_proba'):
        proba = m.predict_proba(Xte)
    else:  # LinearSVC: decision scores are fine for AUC
        proba = m.decision_function(Xte)
        proba = np.c_[-proba, proba] if proba.ndim == 1 else proba
    nclass = len(TASKS[task][1])
    res = {'scores': scores(y[te], p, proba, nclass), 'pred': p.astype(np.int8), 'feats': [POOL[j] for j in feats],
           'seconds': round(time.time() - t0, 1), **extra}
    if name.startswith('rf'):
        res['leaf_classes'] = leaf_class_counts(m, nclass)
        res['importances'] = dict(zip(res['feats'], np.round(m.feature_importances_, 4).tolist()))
        if name in ('rf_hw', 'rf_hw_cw') and run_fold.fold == 0:
            pickle.dump({'model': m, 'feats': res['feats'], 'test_idx': te}, open(os.path.join(OUT, f'{task}_{name}_fold0_model.pkl'), 'wb'))
    pickle.dump(res, open(key, 'wb'))
    log(f'  {task} {name} fold{run_fold.fold}: macroF1={res["scores"]["macro_f1"]:.3f} '
        f'kappa={res["scores"]["kappa"]:.3f} acc={res["scores"]["accuracy"]:.3f} ({res["seconds"]}s)')
    return res


def leaf_class_counts(rf, nclass):
    c = np.zeros(nclass, int)
    for est in rf.estimators_:
        t = est.tree_
        leaves = t.children_left == -1
        c += np.bincount(np.argmax(t.value[leaves, 0, :], axis=1), minlength=nclass)
    return c.tolist()


def bootstrap(y, p, groups, nclass, rng):
    """Participant-level bootstrap on pooled out-of-fold predictions."""
    ug, gi = np.unique(groups, return_inverse=True)
    per = np.zeros((len(ug), nclass, nclass))
    np.add.at(per, (gi, y, p), 1)
    stats = {k: [] for k in ('accuracy', 'balanced_accuracy', 'macro_f1', 'kappa')}
    pcf1 = []
    for _ in range(N_BOOT):
        w = np.bincount(rng.integers(0, len(ug), len(ug)), minlength=len(ug))
        cm = np.tensordot(w, per, 1)
        n, tp = cm.sum(), np.diag(cm)
        rec = tp / np.maximum(cm.sum(1), 1)
        prec = tp / np.maximum(cm.sum(0), 1)
        f1 = 2 * prec * rec / np.maximum(prec + rec, 1e-12)
        pe = (cm.sum(0) * cm.sum(1)).sum() / n ** 2
        acc = tp.sum() / n
        stats['accuracy'].append(acc); stats['balanced_accuracy'].append(rec.mean())
        stats['macro_f1'].append(f1.mean()); stats['kappa'].append((acc - pe) / (1 - pe)); pcf1.append(f1)
    ci = {k: np.percentile(v, [2.5, 97.5]).round(4).tolist() for k, v in stats.items()}
    ci['f1_per_class'] = np.percentile(np.array(pcf1), [2.5, 97.5], axis=0).round(4).T.tolist()
    return ci


def summarize(task, name, folds, y, groups, te_all, rng):
    nclass = len(TASKS[task][1])
    S = [f['scores'] for f in folds]
    agg = {}
    for k in ('accuracy', 'balanced_accuracy', 'macro_f1', 'kappa'):
        v = np.array([s[k] for s in S]); agg[k] = [round(v.mean(), 4), round(v.std(ddof=1), 4)]
    for k in ('precision', 'recall', 'f1', 'auc'):
        if all(k in s for s in S):
            v = np.array([s[k] for s in S]); agg[k] = [v.mean(0).round(4).tolist(), v.std(0, ddof=1).round(4).tolist()]
    cms = np.array([np.array(s['cm']) / np.maximum(np.array(s['cm']).sum(1, keepdims=True), 1) for s in S])
    agg['cm_row_norm_mean'] = cms.mean(0).round(4).tolist()
    agg['cm_row_norm_sd'] = cms.std(0, ddof=1).round(4).tolist()
    pred = np.empty(len(y), np.int8)
    for f, te in zip(folds, te_all):
        pred[te] = f['pred']
    agg['ci95'] = bootstrap(y, pred, groups, nclass, rng)
    for k in ('params', 'leaf_classes', 'importances', 'feats'):
        if k in folds[0]:
            agg[k + '_per_fold'] = [f[k] for f in folds]
    agg['seconds_per_fold'] = [f['seconds'] for f in folds]
    return agg


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--quick', action='store_true')
    ap.add_argument('--only', nargs='*')
    a = ap.parse_args()
    global OUT
    if a.quick:
        OUT = os.path.join(OUT, 'quick'); os.makedirs(os.path.join(OUT, 'cache'), exist_ok=True)
    rng = np.random.default_rng(SEED)
    df = pd.read_csv(CSV, usecols=POOL + ['wsc_id', 'wsc_vst', 'Stage_Label'], engine='pyarrow')
    df = df.dropna(subset=POOL + ['Stage_Label']).reset_index(drop=True)
    if a.quick:
        keep = rng.choice(df.wsc_id.unique(), 120, replace=False)
        df = df[df.wsc_id.isin(keep)].reset_index(drop=True)
    X = df[POOL].to_numpy(np.float32)
    y5 = df.Stage_Label.to_numpy().astype(int)
    g = df.wsc_id.to_numpy()
    log(f'epochs={len(df)} participants={len(np.unique(g))} nights={df.groupby(["wsc_id", "wsc_vst"]).ngroups}')

    grouped = list(StratifiedGroupKFold(5, shuffle=True, random_state=SEED).split(X, y5, g))
    epoch = list(StratifiedKFold(5, shuffle=True, random_state=SEED).split(X, y5))
    assert all(not set(g[tr]) & set(g[te]) for tr, te in grouped)
    split_info = {'participants_per_fold': [len(np.unique(g[te])) for _, te in grouped],
                  'epochs_per_fold': [len(te) for _, te in grouped],
                  'class_share_per_fold': [np.bincount(y5[te], minlength=5).tolist() for _, te in grouped]}
    legacy = [POOL.index(f) for f in LEGACY]

    summary = {'split': split_info, 'n_epochs': int(len(df)), 'n_participants': int(len(np.unique(g))),
               'seed': SEED, 'k_features': K_FEAT, 'n_boot': N_BOOT}
    for task, (lmap, names) in TASKS.items():
        y = lmap[y5]
        # fold-internal feature ranking, cached
        rk_path = os.path.join(OUT, 'cache', f'{task}_ranking.pkl')
        if os.path.exists(rk_path):
            ranks = pickle.load(open(rk_path, 'rb'))
        else:
            ranks = []
            for i, (tr, _) in enumerate(grouped):
                ranks.append(rank_features(X[tr], y[tr], rng)); log(f'{task} ranking fold{i} done')
            pickle.dump(ranks, open(rk_path, 'wb'))
        sel = [r[0] for r in ranks]
        freq = pd.Series([POOL[j] for s in sel for j in s]).value_counts()
        summary.setdefault('feature_selection', {})[task] = {
            'selection_frequency': freq.to_dict(), 'selected_in_all_folds': int((freq == 5).sum()),
            'et_importance_mean': dict(zip(POOL, np.mean([r[1] for r in ranks], 0).round(4).tolist())),
            'mi_mean': dict(zip(POOL, np.mean([r[2] for r in ranks], 0).round(4).tolist()))}

        runs = ['rf_full', 'rf_full_nocw', 'rf_hw', 'rf_hw_cw'] + (['dt', 'lr', 'svm_lin', 'knn', 'xgb', 'lgbm',
                                                   'dt_cw', 'lr_cw', 'svm_lin_cw', 'xgb_cw', 'lgbm_cw',
                                                   'rf_full_legacy_grouped', 'rf_full_legacy_epoch'] if task == '5class' else [])
        if a.only:
            runs = [r for r in runs if r in a.only]
        for name in runs:
            splits = epoch if name.endswith('_legacy_epoch') else grouped
            folds = []
            for i, (tr, te) in enumerate(splits):
                run_fold.fold = i
                feats = legacy if 'legacy' in name else sel[i]
                folds.append(run_fold(task, name, X, y, g, tr, te, feats, rng))
            summary.setdefault('results', {}).setdefault(task, {})[name] = summarize(
                task, name, folds, y, g, [te for _, te in splits], rng)
            json.dump(summary, open(os.path.join(OUT, 'summary.json'), 'w'), indent=1, default=str)
            log(f'{task} {name} summarized')
    log('done')


if __name__ == '__main__':
    main()
