"""Development-only population unusual-day scoring (not a clinical detector)."""
from itertools import combinations
from pathlib import Path
import hashlib
import json
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.ensemble import IsolationForest
from sklearn.pipeline import Pipeline
from src.config import RANDOM_STATE
from src.preprocessing import FeatureData, ParticipantSplit, make_scaler, prepare_feature_data

CONTAMINATIONS = (0.02, 0.05, 0.10)
PRIMARY_CONTAMINATION = 0.05  # Operational starting point, not measured prevalence.
SEEDS = (42, 43, 44)
N_ESTIMATORS = 200
MAX_SAMPLES = 256


def _check_contamination(c):
    if isinstance(c, (bool, np.bool_)) or not isinstance(c, (int, float, np.integer, np.floating)) or not 0 < c <= 0.5:
        raise ValueError('Contamination must be a number in (0, 0.5].')


def make_anomaly_pipeline(contamination=PRIMARY_CONTAMINATION, random_state=RANDOM_STATE):
    _check_contamination(contamination)
    return Pipeline([('scaler', make_scaler()), ('model', IsolationForest(
        n_estimators=N_ESTIMATORS, max_samples=MAX_SAMPLES, contamination=float(contamination),
        max_features=1.0, bootstrap=False, random_state=random_state, n_jobs=1))])


def score_observations(pipeline, X):
    """Positive-oriented unusualness = -score_samples; higher means more unusual.

    decision_function < 0 is flagged. Neither score is a probability.
    """
    Z = pipeline.named_steps['scaler'].transform(X)
    model = pipeline.named_steps['model']
    raw = model.score_samples(Z)
    decision = model.decision_function(Z)
    return pd.DataFrame({'anomaly_score': -raw, 'decision_function': decision,
                         'is_anomaly': decision < 0}, index=X.index)


def threshold_from_training_scores(scores, contamination):
    """Equivalent to sklearn's numeric-contamination offset, with reversed score sign."""
    _check_contamination(contamination)
    scores = np.asarray(scores, dtype=float)
    if scores.ndim != 1 or scores.size == 0 or not np.isfinite(scores).all():
        raise ValueError('Expected finite one-dimensional training scores.')
    return float(-np.percentile(-scores, 100 * contamination))


def flag_scores(scores, threshold):
    return np.asarray(scores) > threshold  # equality is not an anomaly, matching sklearn


def flag_jaccard(a, b):
    a, b = np.asarray(a, dtype=bool), np.asarray(b, dtype=bool)
    if a.shape != b.shape or a.ndim != 1:
        raise ValueError('Flags must be aligned vectors.')
    union = np.logical_or(a,b).sum()
    return float(np.logical_and(a,b).sum()/union) if union else float('nan')


def _check_development(data, split):
    if len(data.X) != len(data.metadata) or not data.X.index.equals(data.metadata.index):
        raise ValueError('Misaligned features and metadata.')
    if set(data.groups) != set(split.development_ids) or set(data.groups) & set(split.held_out_ids):
        raise ValueError('Exactly the development participants are required.')


def manifest_folds(data: FeatureData, split: ParticipantSplit, manifest):
    """Use exact saved participant groups, not version-dependent GroupKFold tie handling."""
    _check_development(data, split)
    if manifest['dataset_sha256'] != split.dataset_sha256:
        raise ValueError('Fold manifest dataset fingerprint mismatch.')
    dev = set(split.development_ids)
    seen = set()
    records = manifest['folds']
    if len(records) != 5:
        raise ValueError('Expected five saved folds.')
    result = []
    for i, f in enumerate(records, 1):
        tr_ids, va_ids = set(f['training_ids']), set(f['validation_ids'])
        if (f['fold'] != i or len(tr_ids)!=len(f['training_ids']) or len(va_ids)!=len(f['validation_ids'])
            or not tr_ids or not va_ids or tr_ids & va_ids or tr_ids | va_ids != dev or seen & va_ids):
            raise ValueError('Invalid or overlapping saved fold membership.')
        tr = np.flatnonzero(data.groups.isin(tr_ids).to_numpy())
        va = np.flatnonzero(data.groups.isin(va_ids).to_numpy())
        if len(tr) != f['training_rows'] or len(va) != f['validation_rows']:
            raise ValueError('Saved fold row counts differ.')
        seen |= va_ids
        result.append((tr,va))
    if seen != dev:
        raise ValueError('Incomplete validation membership.')
    return result


def load_fold_manifest(path: Path, split_path: Path):
    manifest = json.loads(Path(path).read_text(encoding='utf-8'))
    if hashlib.sha256(Path(split_path).read_bytes()).hexdigest() != manifest['split_sha256']:
        raise ValueError('Saved split fingerprint differs from clustering manifest.')
    return manifest


def evaluate_anomaly_candidate_grid(data, split, manifest, contaminations=CONTAMINATIONS, seeds=SEEDS):
    """One fit per fold/seed; numeric contamination only changes the score cutoff.

    Compare identical validation rows across seeds. All metrics descriptive, no labels.
    """
    contaminations, seeds = tuple(contaminations), tuple(seeds)
    if not contaminations or len(set(contaminations)) != len(contaminations):
        raise ValueError('Provide distinct contamination values.')
    for c in contaminations: _check_contamination(c)
    if len(seeds)<2 or len(set(seeds))!=len(seeds):
        raise ValueError('Provide at least two distinct seeds.')
    rows=[]
    for fold,(tr,va) in enumerate(manifest_folds(data,split,manifest),1):
        Xtr,Xva=data.X.iloc[tr],data.X.iloc[va]
        training_scores=[]; validation_scores=[]
        for seed in seeds:
            pipe=make_anomaly_pipeline(PRIMARY_CONTAMINATION,seed).fit(Xtr)
            training_scores.append(score_observations(pipe,Xtr).anomaly_score.to_numpy())
            validation_scores.append(score_observations(pipe,Xva).anomaly_score.to_numpy())
        correlations=[float(spearmanr(validation_scores[i],validation_scores[j]).statistic)
                      for i,j in combinations(range(len(seeds)),2)
                      if np.ptp(validation_scores[i])>0 and np.ptp(validation_scores[j])>0]
        for c in contaminations:
            thresholds=[threshold_from_training_scores(s,c) for s in training_scores]
            flags=[flag_scores(s,t) for s,t in zip(validation_scores,thresholds)]
            jaccards=[flag_jaccard(flags[i],flags[j]) for i,j in combinations(range(len(seeds)),2)]
            valid_j=[v for v in jaccards if np.isfinite(v)]
            rows.append(dict(fold=fold,contamination=c,training_rows=len(tr),validation_rows=len(va),
                threshold=thresholds[0],train_flag_rate=flag_scores(training_scores[0],thresholds[0]).mean(),
                validation_flag_rate=flags[0].mean(),validation_flag_count=int(flags[0].sum()),
                validation_score_mean=validation_scores[0].mean(),
                seed_spearman_mean=np.mean(correlations) if correlations else np.nan,
                seed_spearman_defined_pairs=len(correlations),
                seed_jaccard_mean=np.mean(valid_j) if valid_j else np.nan,
                seed_jaccard_defined_pairs=len(valid_j)))
    return pd.DataFrame(rows)


def run_anomaly_experiments(development_df, split, manifest):
    tables=[]
    for name in ('A','B','C'):
        result=evaluate_anomaly_candidate_grid(prepare_feature_data(development_df,name),split,manifest)
        result.insert(0,'feature_set',name)
        tables.append(result)
    return pd.concat(tables,ignore_index=True)


def summarize_anomaly_experiments(fold_results):
    return (fold_results.groupby(['feature_set','contamination'],as_index=False)
        .agg(folds=('fold','size'),train_flag_rate_mean=('train_flag_rate','mean'),
             validation_flag_rate_mean=('validation_flag_rate','mean'),
             validation_flag_rate_sd=('validation_flag_rate','std'),
             validation_flag_count=('validation_flag_count','sum'),
             validation_rows=('validation_rows','sum'),
             seed_spearman_mean=('seed_spearman_mean','mean'),
             seed_spearman_defined_pairs=('seed_spearman_defined_pairs','sum'),
             seed_jaccard_mean=('seed_jaccard_mean','mean'),
             seed_jaccard_defined_pairs=('seed_jaccard_defined_pairs','sum'))
        .assign(validation_flag_rate_pooled=lambda d:d.validation_flag_count/d.validation_rows))


def fit_development_anomaly(data, split, contamination=PRIMARY_CONTAMINATION, random_state=RANDOM_STATE):
    _check_development(data,split)
    return make_anomaly_pipeline(contamination,random_state).fit(data.X)
