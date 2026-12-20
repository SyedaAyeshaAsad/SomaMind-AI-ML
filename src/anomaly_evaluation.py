"""Paired perturbation tests on the exact development folds."""
import numpy as np
import pandas as pd
from src.preprocessing import prepare_feature_data
from src.anomaly_detection import (manifest_folds, make_anomaly_pipeline,
    score_observations, threshold_from_training_scores, flag_scores)

FEATURES = ('daily_steps', 'sleep_score', 'stress_score')
# Fixed changes in original units. Joint changes use all three shifts.
SHIFTS = {'moderate': (3000, -10, 20), 'large': (6000, -20, 40)}
SCENARIOS = ('more_steps', 'lower_sleep', 'higher_stress', 'joint')
RATES = (.02, .05, .10)
METHODS = ('Isolation Forest', 'Max absolute z')


def perturb(X, scenario, size):
    """Return a separate copy and a mask for rows receiving every requested change."""
    if scenario not in SCENARIOS or size not in SHIFTS or tuple(X.columns) != FEATURES:
        raise ValueError('Unknown scenario, size or feature order.')
    values = X.to_numpy(dtype=float)
    if (not np.isfinite(values).all() or (values < 0).any() or (values[:, 1:] > 100).any()):
        raise ValueError('Expected finite nonnegative steps and scores in [0,100].')
    delta = np.array(SHIFTS[size])
    if scenario != 'joint':
        delta[np.arange(3) != SCENARIOS.index(scenario)] = 0
    changed = values + delta
    valid = ((changed[:, 1:] >= 0) & (changed[:, 1:] <= 100)).all(axis=1)
    return pd.DataFrame(changed[valid], columns=FEATURES, index=X.index[valid]), valid


def max_z(scaler, X):
    """Largest absolute standardized feature using the training-fold scaler."""
    return np.abs(scaler.transform(X)).max(axis=1)


def paired_counts(before, after, threshold):
    a, b = np.asarray(before, float), np.asarray(after, float)
    if (a.ndim != 1 or a.shape != b.shape or not np.isfinite(a).all()
            or not np.isfinite(b).all() or not np.isfinite(threshold)):
        raise ValueError('Expected aligned finite score vectors and finite cutoff.')
    old, new = flag_scores(a, threshold), flag_scores(b, threshold)
    return dict(pairs=len(a), original_flags=int(old.sum()), modified_flags=int(new.sum()),
                newly_flagged=int((~old & new).sum()), cleared=int((old & ~new).sum()),
                increased=int((b > a).sum()), tied=int((b == a).sum()))


def summarize(frame, keys):
    """Pool counts before division so that each eligible pair has equal weight."""
    cols = ['available','pairs','original_flags','modified_flags','newly_flagged',
            'cleared','increased','tied','common_unflagged','common_new']
    t = frame.groupby(keys, sort=False, as_index=False)[cols].sum()
    n = t.pairs.replace(0, np.nan)
    t['excluded'] = t.available - t.pairs
    t['original_rate'] = t.original_flags / n
    t['modified_rate'] = t.modified_flags / n
    t['net_change'] = (t.modified_flags - t.original_flags) / n
    t['score_increase_rate'] = t.increased / n
    t['common_new_rate'] = t.common_new / t.common_unflagged.replace(0,np.nan)
    return t


def evaluate_development(development_df, split, manifest):
    """Run five fits. No saved model writes or scoring of held-out participants."""
    data = prepare_feature_data(development_df, 'A')
    folds = manifest_folds(data, split, manifest)
    if tuple(data.X.columns) != FEATURES or not data.metadata.equals(
            development_df[['participant_id','date']].reset_index(drop=True)):
        raise ValueError('Feature or participant-day alignment mismatch.')
    coverage = development_df.recorded_activity_minutes.to_numpy(float)
    if not np.isfinite(coverage).all() or (coverage < 480).any():
        raise ValueError('Expected coverage-qualified development observations.')
    rows, cutoffs, originals, sensitivity = [], [], [], []
    for fold, (tr, va) in enumerate(folds, 1):
        train, valid = data.X.iloc[tr], data.X.iloc[va]
        pipe = make_anomaly_pipeline(.05, 42).fit(train)
        model, scaler = pipe.named_steps['model'], pipe.named_steps['scaler']
        if model.n_estimators != 200 or model.max_samples != 256:
            raise ValueError('Unexpected Task 3.5 Isolation Forest configuration.')

        def scores(X):
            if X.empty:
                return {m: np.array([], float) for m in METHODS}
            return {METHODS[0]: score_observations(pipe,X).anomaly_score.to_numpy(),
                    METHODS[1]: max_z(scaler,X)}

        fit_scores, base = scores(train), scores(valid)
        thresholds = {}
        for rate in RATES:
            for method in METHODS:
                v = fit_scores[method]
                cutoff = threshold_from_training_scores(v,rate)
                if method == METHODS[0] and rate == .05:
                    if not np.isclose(cutoff,-model.offset_,atol=1e-12,rtol=0):
                        raise ValueError('Primary threshold mismatch.')
                    cutoff = -model.offset_
                thresholds[method,rate] = cutoff
                cutoffs.append(dict(fold=fold,method=method,rate=rate,threshold=cutoff,
                    training_rows=len(tr),validation_rows=len(va),
                    training_flags=int(flag_scores(v,cutoff).sum())))
                originals.append(dict(fold=fold,method=method,rate=rate,days=len(va),
                    flags=int(flag_scores(base[method],cutoff).sum())))
        for scenario in SCENARIOS:
            for size in SHIFTS:
                changed, valid_mask = perturb(valid,scenario,size)
                after = scores(changed)
                before = {m:base[m][valid_mask] for m in METHODS}
                for rate in RATES:
                    common = np.logical_and.reduce([before[m] <= thresholds[m,rate] for m in METHODS])
                    for minutes in ((480,600,720) if rate==.05 else (480,)):
                        keep = coverage[va][valid_mask] >= minutes
                        for method in METHODS:
                            cutoff = thresholds[method,rate]
                            counts = paired_counts(before[method][keep],after[method][keep],cutoff)
                            row = dict(fold=fold,method=method,rate=rate,scenario=scenario,size=size,
                                minimum_minutes=minutes,available=int((coverage[va]>=minutes).sum()),
                                common_unflagged=int((common & keep).sum()),
                                common_new=int((common & keep & (after[method]>cutoff)).sum()),**counts)
                            if minutes == 480:
                                rows.append(row)
                            if rate == .05:
                                sensitivity.append(row)
    keys = ['scenario','size','method','rate']
    folds_table = pd.DataFrame(rows)
    pooled = summarize(folds_table,keys)
    original = pd.DataFrame(originals).groupby(['method','rate'],as_index=False)[['days','flags']].sum()
    original['flag_share'] = original['flags']/original.days
    return dict(training_thresholds=pd.DataFrame(cutoffs), original_summary=original,
                fold_metrics=summarize(folds_table,['fold']+keys),
                scenario_summary=pooled[pooled.rate==.05].reset_index(drop=True),
                threshold_sensitivity=pooled,
                coverage_sensitivity=summarize(pd.DataFrame(sensitivity),keys+['minimum_minutes']))
