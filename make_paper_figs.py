"""Manuscript figures from the re-run: fold-internal feature ranking (5-class) and correlation of selected features."""
import os, json
os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")
import numpy as np, pandas as pd
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
import rerun_staging as R
from labels import disp

S = json.load(open(os.path.join(R.OUT, 'summary.json')))
fs = S['feature_selection']['5class']
FIG = os.path.join(R.OUT, 'figures')
et, mi, freq = pd.Series(fs['et_importance_mean']), pd.Series(fs['mi_mean']), pd.Series(fs['selection_frequency'])
plt.rcParams.update({'font.size': 8})

def bars(series, label, fname, n=30):
    s = series.sort_values(ascending=False).head(n)[::-1]
    col = ['#1f4e79' if freq.get(f, 0) == 5 else ('#6fa8dc' if freq.get(f, 0) > 0 else '#bbbbbb') for f in s.index]
    fig, ax = plt.subplots(figsize=(3.45, 4.6), dpi=600)
    ax.barh(range(len(s)), s.values, color=col)
    ax.set_yticks(range(len(s)), [disp(f) for f in s.index], fontsize=7); ax.set_xlabel(label, fontsize=8)
    ax.tick_params(axis='x', labelsize=7)
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color='#1f4e79', label='selected in 5/5 folds'), Patch(color='#6fa8dc', label='selected in 1-4 folds'),
                       Patch(color='#bbbbbb', label='not selected')], fontsize=6, loc='lower right')
    fig.tight_layout(); fig.savefig(os.path.join(FIG, fname), dpi=600); plt.close(fig)

bars(et, 'Extra Trees importance (fold mean)', 'rank_et.png')
bars(mi, 'Mutual information (nats, fold mean)', 'rank_mi.png')

sel = [f for f, c in freq.items() if c == 5]
df = pd.read_csv(R.CSV, usecols=sel, engine='pyarrow').sample(200_000, random_state=R.SEED)
c = df[sel].corr().values
fig, ax = plt.subplots(figsize=(3.45, 3.3), dpi=600)
im = ax.imshow(c, cmap='RdBu_r', vmin=-1, vmax=1)
lab = [disp(f) for f in sel]
ax.set_xticks(range(len(sel)), lab, rotation=90, fontsize=5.5); ax.set_yticks(range(len(sel)), lab, fontsize=5.5)
cb = fig.colorbar(im, fraction=0.046, pad=0.03); cb.ax.tick_params(labelsize=6); cb.set_label("Pearson's r", fontsize=7)
fig.tight_layout(); fig.savefig(os.path.join(FIG, 'corr_selected.png'), dpi=600); plt.close(fig)
print(len(sel), 'stable features; max |r| off-diagonal', np.abs(c - np.eye(len(sel))).max().round(3))
