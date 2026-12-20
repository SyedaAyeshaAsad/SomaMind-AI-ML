"""Chronological development-only evaluation of the existing personal detector."""
from dataclasses import asdict
from itertools import product

import numpy as np
import pandas as pd

from src.anomaly_detection import manifest_folds
from src.preprocessing import prepare_feature_data
from src.personal_baseline import (BaselineConfig, HISTORY_REQUIREMENTS, LOOKBACK_DAYS,
                                   score_personal_history, summarize_personal_days)

PRIMARY = BaselineConfig(14, 30, 60, 3.5)
THRESHOLDS = (3.0, 3.5, 4.0)
KEYS = ['participant_id', 'date']


def _ratio(a, b):
    return float(a / b) if b else np.nan


def audit_history(rows, scores, config):
    """Independently reconstruct the expected count and endpoints for every day."""
    expected = []
    for pid, group in rows.sort_values(KEYS).groupby('participant_id', sort=False):
        dates = pd.DatetimeIndex(group.date)
        for i, current in enumerate(dates):
            start = max(i-config.max_history, dates.searchsorted(
                current-pd.Timedelta(days=config.lookback_days), side='left'))
            expected.append((pid, current, i-start, dates[start] if start<i else pd.NaT,
                             dates[i-1] if start<i else pd.NaT))
    check = pd.DataFrame(expected, columns=KEYS+['n','first','last'])
    names = {'daily_steps','sleep_score','stress_score'}
    if (len(scores)!=3*len(rows) or set(scores.feature)!=names
            or scores.duplicated(KEYS+['feature']).any()):
        raise ValueError('Missing or duplicated feature scores.')
    a = scores.merge(check, on=KEYS, how='left', validate='many_to_one')
    if not a.history_count.eq(a.n).all():
        raise ValueError('History count mismatch.')
    for actual, wanted in [('history_first_date','first'),('history_last_date','last')]:
        if not (a[actual].eq(a[wanted]) | (a[actual].isna() & a[wanted].isna())).all():
            raise ValueError('History endpoint mismatch.')
    return len(check)


def day_metrics(days):
    """Pool participant-days and also give each participant with decisions equal weight."""
    f = days.personal_flag
    decided = f.notna()
    n, flags = int(decided.sum()), int(f.sum())
    people = days.groupby('participant_id').personal_flag
    return dict(days=len(days), participants=people.ngroups,
                insufficient=int(days.status.eq('insufficient_history').sum()),
                history_ready=int(days.status.ne('insufficient_history').sum()),
                indeterminate=int(days.status.eq('indeterminate').sum()),
                fully_assessed=int(days.assessed_features.eq(days.total_features).sum()),
                decided=n, flagged=flags, unflagged=n-flags,
                participants_decided=int((people.count()>0).sum()),
                participants_flagged=int((people.sum()>0).sum()),
                availability=_ratio(n,len(days)), flag_rate=_ratio(flags,n),
                equal_person_flag_rate=float(people.mean().dropna().mean()) if n else np.nan)


def compare_days(reference, candidate):
    """Compare only shared determinate keys and report availability changes separately."""
    a = reference.set_index(KEYS,verify_integrity=True).personal_flag.sort_index()
    b = candidate.set_index(KEYS,verify_integrity=True).personal_flag.sort_index()
    if not a.index.equals(b.index):
        raise ValueError('Participant-day mismatch.')
    both = a.notna() & b.notna()
    x, y = a[both], b[both]
    return dict(shared_decided=len(x), gained_decisions=int((a.isna() & b.notna()).sum()),
                lost_decisions=int((a.notna() & b.isna()).sum()),
                added_flags=int((~x & y).sum()), removed_flags=int((x & ~y).sum()),
                agreement=_ratio((x==y).sum(),len(x)),
                flag_jaccard=_ratio((x & y).sum(),(x | y).sum()))


def feature_metrics(scores):
    records=[]
    for feature,g in scores.groupby('feature'):
        flags=g.is_personal_deviation.fillna(False)
        records.append(dict(feature=feature, assessed=int(g.is_personal_deviation.count()),
            flags=int(flags.sum()), above=int((flags & g.direction.eq('above')).sum()),
            below=int((flags & g.direction.eq('below')).sum()),
            zero_mad_match=int(g.status.eq('zero_mad_match').sum()),
            zero_mad_change=int(g.status.eq('zero_mad_change').sum()),
            insufficient=int(g.status.eq('insufficient_history').sum())))
    return pd.DataFrame(records)


def evaluate_development(development_df, split, manifest):
    """Use original fold membership for reporting only. Personal histories never pool people."""
    data=prepare_feature_data(development_df,'A')
    folds=manifest_folds(data,split,manifest)
    if not data.metadata.equals(development_df[KEYS].reset_index(drop=True)):
        raise ValueError('Misaligned daily keys.')
    rows=development_df.reset_index(drop=True)
    primary_scores=score_personal_history(rows,PRIMARY)
    primary_days=summarize_personal_days(primary_scores)
    settings=[]
    for minimum,window,threshold in product(HISTORY_REQUIREMENTS,LOOKBACK_DAYS,THRESHOLDS):
        config=BaselineConfig(minimum,30,window,threshold)
        if config==PRIMARY:
            scores, days=primary_scores,primary_days
        else:
            scores=score_personal_history(rows,config)
            days=summarize_personal_days(scores)
        checked=audit_history(rows,scores,config)
        settings.append(dict(**asdict(config), audited_days=checked, **day_metrics(days),
                             **compare_days(primary_days,days)))
    by_fold=[]
    for number,(_,va) in enumerate(folds,1):
        ids=data.groups.iloc[va].unique()
        sub=primary_days.loc[primary_days.participant_id.isin(ids)]
        if len(sub)!=len(va):
            raise ValueError('Fold size mismatch.')
        by_fold.append(dict(fold=number,**day_metrics(sub)))
    grid=pd.DataFrame(settings)
    anchor=grid[(grid.min_history==14)&(grid.lookback_days==60)]
    return dict(primary_summary=pd.DataFrame([day_metrics(primary_days)]),
                sensitivity_grid=grid, threshold_sensitivity=anchor.reset_index(drop=True),
                history_sensitivity=grid[grid.threshold==3.5].reset_index(drop=True),
                feature_summary=feature_metrics(primary_scores),fold_summary=pd.DataFrame(by_fold))
