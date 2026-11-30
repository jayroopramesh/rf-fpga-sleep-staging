"""Cohort statistics for the staging epoch set (reported in Section III-A)."""
import json, os
import pandas as pd
import rerun_staging as R
df = pd.read_csv(R.CSV, usecols=['wsc_id', 'wsc_vst', 'ahi', 'Stage_Label'], engine='pyarrow')
n = df.drop_duplicates(['wsc_id', 'wsc_vst'])
v = n.groupby('wsc_id').size()
out = {'epochs': len(df), 'participants': int(df.wsc_id.nunique()), 'recordings': len(n),
       'participants_2plus_visits': int((v >= 2).sum()), 'visits_hist': {int(k): int(c) for k, c in v.value_counts().sort_index().items()},
       'ahi_mean': round(n.ahi.mean(), 1), 'ahi_sd': round(n.ahi.std(), 1), 'ahi_median': round(n.ahi.median(), 1),
       'pct_nights_ahi_ge5': round((n.ahi >= 5).mean() * 100, 1), 'pct_ge15': round((n.ahi >= 15).mean() * 100, 1),
       'pct_ge30': round((n.ahi >= 30).mean() * 100, 1),
       'stage_counts': {int(k): int(c) for k, c in df.Stage_Label.value_counts().sort_index().items()}}
json.dump(out, open(os.path.join(R.OUT, 'cohort.json'), 'w'), indent=1); print(out)
