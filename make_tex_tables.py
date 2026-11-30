"""Emit LaTeX table bodies for the manuscript from results/*.json (no hand-copied numbers)."""
import json, os, numpy as np
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'results')
S = json.load(open(f'{D}/summary.json')); H = json.load(open(f'{D}/hw_hardvote.json')); res = S['results']
LAB = {'2class': ['Wake', 'Sleep'], '3class': ['Wake', 'NREM', 'REM'], '5class': ['Wake', 'N1', 'N2', 'N3+N4', 'REM']}
out = {}
pm = lambda v, k=None: f"{v[0][k]*100:.1f} $\\pm$ {v[1][k]*100:.1f}" if k is not None else f"{v[0]*100:.1f} $\\pm$ {v[1]*100:.1f}"
pm3 = lambda v: f"{v[0]:.3f} $\\pm$ {v[1]:.3f}"
ci = lambda c, p=True: f"[{c[0]*100:.1f}, {c[1]*100:.1f}]" if p else f"[{c[0]:.3f}, {c[1]:.3f}]"

def perclass(r, labels, auc_src):
    rows = []
    for i, l in enumerate(labels):
        rows.append(f"{l} & {pm(r['precision'], i)} & {pm(r['recall'], i)} & {pm(r['f1'], i)} & {pm(auc_src['auc'], i)} \\\\")
    return '\n'.join(rows)

for t in LAB:
    out[f'pc_{t}_full'] = perclass(res[t]['rf_full'], LAB[t], res[t]['rf_full'])
out['pc_5class_hw'] = perclass(H['5class']['rf_hw'], LAB['5class'], res['5class']['rf_hw'])
rows = []
name = {'rf_full': 'Full RF', 'rf_hw': 'RF-HW', 'rf_hw_cw': 'RF-HW (class-weighted)'}
tname = {'2class': 'Wake/Sleep', '3class': 'W/NREM/REM', '5class': 'Five-class'}
for t in LAB:
    for m in ('rf_full', 'rf_hw', 'rf_hw_cw'):
        r = H[t][m] if m != 'rf_full' else res[t][m]; c = r['ci95']
        rows.append(f"{tname[t] if m=='rf_full' else ''} & {name[m]} & {pm(r['accuracy'])} & {pm(r['balanced_accuracy'])} & {pm3(r['macro_f1'])} & {pm3(r['kappa'])} \\\\")
    rows.append('\\midrule' if t != '5class' else '')
out['summary'] = '\n'.join(x for x in rows if x)
rows = []
fu, hw, cw = res['5class']['rf_full'], H['5class']['rf_hw'], H['5class']['rf_hw_cw']
for i, l in enumerate(LAB['5class']):
    a, b, c = fu['f1'][0][i]*100, hw['f1'][0][i]*100, cw['f1'][0][i]*100
    rows.append(f"{l} & {a:.1f} & {b:.1f} & ${b-a:+.1f}$ & {c:.1f} & ${c-b:+.1f}$ \\\\")
rows.append('\\midrule')
rows.append(f"Macro-F1 & {fu['macro_f1'][0]:.3f} & {hw['macro_f1'][0]:.3f} & ${hw['macro_f1'][0]-fu['macro_f1'][0]:+.3f}$ & {cw['macro_f1'][0]:.3f} & ${cw['macro_f1'][0]-hw['macro_f1'][0]:+.3f}$ \\\\")
rows.append(f"$\\kappa$ & {fu['kappa'][0]:.3f} & {hw['kappa'][0]:.3f} & ${hw['kappa'][0]-fu['kappa'][0]:+.3f}$ & {cw['kappa'][0]:.3f} & ${cw['kappa'][0]-hw['kappa'][0]:+.3f}$ \\\\")
out['pruning'] = '\n'.join(rows)
bn = {'lr': 'Logistic regression$^\\dagger$', 'svm_lin': 'Linear SVM$^\\dagger$', 'knn': '$k$-NN ($k=25$)$^\\dagger$', 'dt': 'Decision tree (depth 20)',
      'xgb': 'XGBoost (300 trees)', 'lgbm': 'LightGBM (300 trees)', 'rf_full': 'Random forest (full)', 'rf_hw': 'Random forest (RF-HW)'}
rows = []
for m in bn:
    r = H['5class'][m] if m in H['5class'] else res['5class'][m]
    rows.append(f"{bn[m]} & {pm(r['accuracy'])} & {pm(r['balanced_accuracy'])} & {pm3(r['macro_f1'])} & {pm3(r['kappa'])} \\\\")
out['baselines'] = '\n'.join(rows)
pn = {'rf_full_legacy_epoch': 'Epoch-level & AHI-ranked (original list)', 'rf_full_legacy_grouped': 'Subject-level & AHI-ranked (original list)',
      'rf_full': 'Subject-level & Stage-ranked, inside each fold'}
out['protocol'] = '\n'.join(f"{pn[m]} & {pm(res['5class'][m]['accuracy'])} & {pm3(res['5class'][m]['macro_f1'])} & {pm3(res['5class'][m]['kappa'])} \\\\" for m in pn)
for k in ('rf_full', 'rf_hw', 'rf_hw_cw'):
    lc = np.array(res['5class'][k]['leaf_classes_per_fold'][0]); out[f'leaf_{k}'] = ' / '.join(f'{v/lc.sum()*100:.1f}' for v in lc)
out['ci'] = {t: {m: (H[t][m] if m != 'rf_full' else res[t][m])['ci95'] for m in ('rf_full', 'rf_hw', 'rf_hw_cw')} for t in LAB}
json.dump(out, open(f'{D}/tex_tables.json', 'w'), indent=1)
for k, v in out.items():
    if k != 'ci': print('==', k); print(v)
