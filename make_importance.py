"""Impurity-importance figure for the five-class full RF (mean ± SD over folds)."""
import json, pandas as pd
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from labels import disp
S = json.load(open('results/summary.json'))
imp = pd.DataFrame(S['results']['5class']['rf_full']['importances_per_fold']).fillna(0)
m, sd = imp.mean(), imp.std(ddof=1); o = m.sort_values(ascending=False).head(20)[::-1]
NL = {'lempelziv', 'spectral_welch', 'approxen', 'sampen', 'permen', 'petrosian', 'hjorthmobility', 'hjorthcomplexity', 'dfa', 'katz', 'higuchi'}
fig, ax = plt.subplots(figsize=(3.45, 4.0), dpi=600)
ax.barh(range(len(o)), o.values, xerr=sd[o.index].values, color=['#1f4e79' if f in NL else '#e69f00' for f in o.index], error_kw=dict(lw=.5, capsize=1.5))
ax.set_yticks(range(len(o)), [disp(f) for f in o.index], fontsize=7); ax.set_xlabel('Impurity importance (mean ± SD over folds)', fontsize=7); ax.tick_params(axis='x', labelsize=7)
ax.legend(handles=[Patch(color='#1f4e79', label='non-linear'), Patch(color='#e69f00', label='DWT sub-band statistic')], fontsize=6, loc='lower right')
fig.tight_layout(); fig.savefig('results/figures/importance_5class.pdf'); fig.savefig('results/figures/importance_5class.png')
print(o[::-1].round(3).head(8).to_dict())
