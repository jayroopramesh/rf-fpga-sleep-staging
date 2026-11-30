"""Build manuscript tables/figures from results/summary.json (+ hard-vote metrics for the hardware RF)."""
import os, json, pickle
os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")
import numpy as np, pandas as pd
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
import rerun_staging as R
from sklearn.model_selection import StratifiedGroupKFold

OUT = R.OUT
S = json.load(open(os.path.join(OUT, 'summary.json')))
FIG = os.path.join(OUT, 'figures'); os.makedirs(FIG, exist_ok=True)
NAMES = {'rf_full': 'RF (full, tuned)', 'rf_hw': 'RF-HW (10 trees, depth 9)', 'rf_hw_cw': 'RF-HW, class-weighted',
         'dt': 'Decision tree', 'lr': 'Logistic regression', 'svm_lin': 'Linear SVM', 'knn': 'k-NN (k=25)',
         'xgb': 'XGBoost', 'lgbm': 'LightGBM', 'rf_full_legacy_epoch': 'Original protocol: epoch-level CV, AHI-ranked features',
         'rf_full_legacy_grouped': 'Subject-level CV, AHI-ranked features (original list)'}


def pm(v, pct=True, d=1):
    m, s = v
    return f'{m*100:.{d}f} ± {s*100:.{d}f}' if pct else f'{m:.3f} ± {s:.3f}'


def ci(v, pct=True):
    return f'[{v[0]*100:.1f}, {v[1]*100:.1f}]' if pct else f'[{v[0]:.3f}, {v[1]:.3f}]'


def hard_vote_hw():
    """Re-fit RF-HW per fold (same seed -> identical model) and score the FPGA's hard majority vote."""
    path = os.path.join(OUT, 'hw_hardvote.json')
    if os.path.exists(path):
        return json.load(open(path))
    df = pd.read_csv(R.CSV, usecols=R.POOL + ['wsc_id', 'Stage_Label'], engine='pyarrow')
    df = df.dropna(subset=R.POOL + ['Stage_Label']).reset_index(drop=True)
    X = df[R.POOL].to_numpy(np.float32); y5 = df.Stage_Label.to_numpy().astype(int); g = df.wsc_id.to_numpy()
    folds = list(StratifiedGroupKFold(5, shuffle=True, random_state=R.SEED).split(X, y5, g))
    out = {}
    for task, (lmap, names) in R.TASKS.items():
        y = lmap[y5]; k = len(names)
        ranks = pickle.load(open(os.path.join(OUT, 'cache', f'{task}_ranking.pkl'), 'rb'))
        for name in ('rf_hw', 'rf_hw_cw'):
            per, pred = [], np.empty(len(y), np.int8)
            for i, (tr, te) in enumerate(folds):
                f = ranks[i][0]
                m = R.models(task, None)[name]().fit(X[tr][:, f], y[tr])
                votes = np.stack([e.predict(X[te][:, f]).astype(int) for e in m.estimators_])
                p = np.array([np.bincount(v, minlength=k).argmax() for v in votes.T])   # ties -> lowest class (RTL rule)
                pred[te] = p
                per.append(R.scores(y[te], p, None, k))
            agg = {m_: [float(np.mean([s[m_] for s in per])), float(np.std([s[m_] for s in per], ddof=1))]
                   for m_ in ('accuracy', 'balanced_accuracy', 'macro_f1', 'kappa')}
            for m_ in ('precision', 'recall', 'f1'):
                v = np.array([s[m_] for s in per]); agg[m_] = [v.mean(0).tolist(), v.std(0, ddof=1).tolist()]
            cms = np.array([np.array(s['cm']) / np.array(s['cm']).sum(1, keepdims=True) for s in per])
            agg['cm_row_norm_mean'] = cms.mean(0).tolist(); agg['cm_row_norm_sd'] = cms.std(0, ddof=1).tolist()
            agg['ci95'] = R.bootstrap(y, pred, g, k, np.random.default_rng(R.SEED))
            agg['agreement_with_soft_vote'] = None
            out.setdefault(task, {})[name] = agg
            print(task, name, 'hard-vote macroF1', round(agg['macro_f1'][0], 4))
    json.dump(out, open(path, 'w'), indent=1)
    return out


def cm_fig(mean, sd, labels, title, fname):
    mean, sd = np.array(mean), np.array(sd)
    fig, ax = plt.subplots(figsize=(3.4 + 0.35 * len(labels), 3.0 + 0.3 * len(labels)), dpi=600)
    ax.imshow(mean, cmap='Blues', vmin=0, vmax=1)
    for i in range(len(labels)):
        for j in range(len(labels)):
            ax.text(j, i, f'{mean[i, j]*100:.1f}\n±{sd[i, j]*100:.1f}', ha='center', va='center', fontsize=8,
                    color='white' if mean[i, j] > 0.55 else 'black')
    ax.set_xticks(range(len(labels)), labels, fontsize=9); ax.set_yticks(range(len(labels)), labels, fontsize=9)
    ax.set_xlabel('Predicted stage', fontsize=10); ax.set_ylabel('True stage', fontsize=10); ax.set_title(title, fontsize=10)
    fig.tight_layout(); fig.savefig(os.path.join(FIG, fname)); fig.savefig(os.path.join(FIG, fname.replace('.png', '.pdf'))); plt.close(fig)


def main():
    hv = hard_vote_hw()
    res = S['results']; L = []
    L.append(f"# Re-run results (subject-level 5-fold CV, {S['n_participants']} participants, {S['n_epochs']:,} epochs)\n")
    L.append(f"Participants per fold: {S['split']['participants_per_fold']}; epochs per fold: {S['split']['epochs_per_fold']}. "
             f"Seed {S['seed']}; top-{S['k_features']} features ranked inside each training fold; {S['n_boot']} participant-bootstrap resamples.\n")
    L.append('RF-HW rows use the hardware hard majority vote (ties -> lowest class index, as in MajorityVote.v).\n')
    L.append('## Table A. Summary metrics (mean ± SD across folds; 95% participant-bootstrap CI)\n')
    L.append('| Task | Model | Accuracy (%) | Balanced acc. (%) | Macro-F1 | κ |\n|---|---|---|---|---|---|')
    for task in R.TASKS:
        for name in ('rf_full', 'rf_hw', 'rf_hw_cw'):
            r = hv[task][name] if name in hv.get(task, {}) else res[task][name]
            c = r['ci95']
            L.append(f"| {task} | {NAMES[name]} | {pm(r['accuracy'])} {ci(c['accuracy'])} | {pm(r['balanced_accuracy'])} {ci(c['balanced_accuracy'])} "
                     f"| {pm(r['macro_f1'], False)} {ci(c['macro_f1'], False)} | {pm(r['kappa'], False)} {ci(c['kappa'], False)} |")
    for task, (_, labels) in R.TASKS.items():
        L.append(f'\n## Table B-{task}. Per-class metrics, full RF (mean ± SD, %)\n')
        L.append('| Class | Precision | Recall | F1 | AUC (one-vs-rest) |\n|---|---|---|---|---|')
        r = res[task]['rf_full']
        for i, lab in enumerate(labels):
            g = lambda k: f"{r[k][0][i]*100:.1f} ± {r[k][1][i]*100:.1f}"
            L.append(f"| {lab} | {g('precision')} | {g('recall')} | {g('f1')} | {g('auc')} |")
        cm_fig(r['cm_row_norm_mean'], r['cm_row_norm_sd'], labels, f'Full RF, {task}', f'cm_{task}_full.png')
        h = hv[task]['rf_hw']; cm_fig(h['cm_row_norm_mean'], h['cm_row_norm_sd'], labels, f'RF-HW (FPGA), {task}', f'cm_{task}_hw.png')
    labels = R.TASKS['5class'][1]
    L.append('\n## Table C. Effect of pruning on per-class F1, five-class (mean ± SD, %)\n')
    L.append('| Class | Full RF | RF-HW | Δ | RF-HW class-weighted | Δ vs RF-HW |\n|---|---|---|---|---|---|')
    fu, hw, cw = res['5class']['rf_full'], hv['5class']['rf_hw'], hv['5class']['rf_hw_cw']
    for i, lab in enumerate(labels):
        a, b, c = fu['f1'][0][i] * 100, hw['f1'][0][i] * 100, cw['f1'][0][i] * 100
        L.append(f"| {lab} | {a:.1f} ± {fu['f1'][1][i]*100:.1f} | {b:.1f} ± {hw['f1'][1][i]*100:.1f} | {b-a:+.1f} | {c:.1f} ± {cw['f1'][1][i]*100:.1f} | {c-b:+.1f} |")
    L.append(f"| Macro-F1 | {fu['macro_f1'][0]:.3f} | {hw['macro_f1'][0]:.3f} | {hw['macro_f1'][0]-fu['macro_f1'][0]:+.3f} | {cw['macro_f1'][0]:.3f} | {cw['macro_f1'][0]-hw['macro_f1'][0]:+.3f} |")
    L.append('\n### Leaf-class distribution (real leaves only, summed over trees, fold 0)\n')
    L.append('| Model | ' + ' | '.join(labels) + ' |\n|---|' + '---|' * len(labels))
    for name in ('rf_full', 'rf_hw', 'rf_hw_cw'):
        lc = np.array(res['5class'][name]['leaf_classes_per_fold'][0]); L.append(f"| {NAMES[name]} | " + ' | '.join(f'{v:,} ({v/lc.sum()*100:.1f}%)' for v in lc) + ' |')
    L.append('\n## Table D. Classifier comparison, five-class (same folds and features)\n')
    L.append('| Model | Accuracy (%) | Balanced acc. (%) | Macro-F1 | κ | Train s/fold |\n|---|---|---|---|---|---|')
    for name in ('lr', 'svm_lin', 'knn', 'dt', 'rf_full', 'xgb', 'lgbm', 'rf_hw'):
        r = hv['5class'][name] if name in hv['5class'] else res['5class'][name]
        sec = np.mean(res['5class'][name]['seconds_per_fold'])
        L.append(f"| {NAMES[name]} | {pm(r['accuracy'])} | {pm(r['balanced_accuracy'])} | {pm(r['macro_f1'], False)} | {pm(r['kappa'], False)} | {sec:.0f} |")
    L.append(f"\nTraining caps: {R.TRAIN_CAP} epochs (stratified subsample of the training fold).\n")
    L.append('## Table E. Effect of the evaluation protocol, five-class full RF\n')
    L.append('| Protocol | Accuracy (%) | Macro-F1 | κ |\n|---|---|---|---|')
    for name in ('rf_full_legacy_epoch', 'rf_full_legacy_grouped', 'rf_full'):
        r = res['5class'][name]; lab = NAMES.get(name) if name != 'rf_full' else 'Subject-level CV, fold-internal stage-ranked features (revised)'
        L.append(f"| {lab} | {pm(r['accuracy'])} | {pm(r['macro_f1'], False)} | {pm(r['kappa'], False)} |")
    L.append('\n## Hyperparameters selected per fold (full RF, inner grouped split)\n')
    for task in R.TASKS:
        L.append(f"- {task}: {res[task]['rf_full']['params_per_fold']}")
    L.append('\n## Feature selection stability (features selected in all 5 folds)\n')
    for task in R.TASKS:
        fs = S['feature_selection'][task]
        top = [f for f, c in fs['selection_frequency'].items() if c == 5]
        L.append(f"- {task}: {fs['selected_in_all_folds']}/{S['k_features']} in all folds: {', '.join(top)}")
    imp = pd.DataFrame(res['5class']['rf_full']['importances_per_fold']).fillna(0).mean().sort_values(ascending=False)  # 0 when not selected
    L.append('\n## Mean impurity importance, five-class full RF (top 12)\n')
    L.append('\n'.join(f'- {k}: {v:.3f}' for k, v in imp.head(12).items()))
    open(os.path.join(OUT, 'tables.md'), 'w').write('\n'.join(L) + '\n')
    print('\n'.join(L))


if __name__ == '__main__':
    main()
