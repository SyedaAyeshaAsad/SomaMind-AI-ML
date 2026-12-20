"""Development-only K-Means experiments for SomaMind."""
from itertools import combinations
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score, silhouette_score
from sklearn.pipeline import Pipeline
from src.config import RANDOM_STATE
from src.preprocessing import (
    FeatureData, ParticipantSplit, make_scaler, iter_development_folds,
    get_feature_columns,
)

K_VALUES = tuple(range(2, 9))
SEEDS = (42, 43, 44)
N_INIT = 20
MIN_CLUSTER_SHARE = 0.05
MIN_SEED_ARI = 0.80
SILHOUETTE_TOLERANCE = 0.02


def make_clustering_pipeline(k: int, random_state: int = RANDOM_STATE) -> Pipeline:
    """Return a fresh pipeline; call fit only on training data."""
    if type(k) is not int or k < 2:
        raise ValueError('k must be an integer >= 2.')
    return Pipeline([
        ('scaler', make_scaler()),
        ('model', KMeans(n_clusters=k, random_state=random_state, n_init=N_INIT,
                         max_iter=300, algorithm='lloyd')),
    ])


def safe_silhouette(X_scaled, labels) -> float:
    """Undefined for fewer than 2 occupied clusters or one label per row."""
    n_labels = len(np.unique(labels))
    if not 2 <= n_labels < len(labels):
        return float('nan')
    return float(silhouette_score(X_scaled, labels))


def cluster_counts(labels, k: int) -> np.ndarray:
    labels = np.asarray(labels)
    if labels.ndim != 1 or labels.size == 0 or labels.dtype.kind not in 'iu' or (labels < 0).any() or (labels >= k).any():
        raise ValueError('Invalid cluster labels.')
    return np.bincount(labels, minlength=k)


def evaluate_candidate(data: FeatureData, split: ParticipantSplit, k: int,
                       seeds=SEEDS) -> pd.DataFrame:
    """One row per fold, primary seed metrics and seed stability on identical validation rows."""
    seeds = tuple(seeds)
    if len(seeds) < 2 or len(set(seeds)) != len(seeds):
        raise ValueError('Provide at least two distinct seeds.')
    rows = []
    for fold, (tr, va) in enumerate(iter_development_folds(data, split), 1):
        X_train, X_val = data.X.iloc[tr], data.X.iloc[va]
        if k >= len(X_train):
            raise ValueError('k must be smaller than the training fold.')
        predictions = []
        for i, seed in enumerate(seeds):
            pipe = make_clustering_pipeline(k, seed).fit(X_train)
            pred = pipe.predict(X_val)
            predictions.append(pred)
            if i == 0:
                model = pipe.named_steps['model']
                Z_val = pipe.named_steps['scaler'].transform(X_val)
                train_counts = cluster_counts(model.labels_, k)
                val_counts = cluster_counts(pred, k)
                # Inertia on unseen rows: sum of squared distances to their assigned centers.
                distances = pipe.transform(X_val)
                row = dict(k=k, fold=fold, training_rows=len(tr), validation_rows=len(va),
                           validation_silhouette=safe_silhouette(Z_val, pred),
                           train_inertia_per_row=float(model.inertia_ / len(tr)),
                           validation_inertia_per_row=float(np.square(distances.min(axis=1)).mean()),
                           train_min_share=float(train_counts.min()/len(tr)),
                           validation_min_share=float(val_counts.min()/len(va)),
                           train_occupied=int(np.count_nonzero(train_counts)),
                           validation_occupied=int(np.count_nonzero(val_counts)))
        aris = [adjusted_rand_score(a, b) for a,b in combinations(predictions, 2)]
        row['seed_ari_mean'] = float(np.mean(aris))
        row['seed_ari_min'] = float(np.min(aris))
        rows.append(row)
    return pd.DataFrame(rows)


def run_clustering_experiments(development_df: pd.DataFrame, split: ParticipantSplit,
                               feature_sets=('A','B','C'), k_values=K_VALUES) -> pd.DataFrame:
    """Use exactly the development participants for every candidate."""
    from src.preprocessing import prepare_feature_data
    frames = []
    for feature_set in feature_sets:
        data = prepare_feature_data(development_df, feature_set)
        for k in k_values:
            frame = evaluate_candidate(data, split, k)
            frame.insert(0, 'feature_set', feature_set)
            frames.append(frame)
    if not frames:
        raise ValueError('No clustering candidates supplied.')
    return pd.concat(frames, ignore_index=True)


def summarize_experiments(fold_results: pd.DataFrame) -> pd.DataFrame:
    summary = (fold_results.groupby(['feature_set','k'], sort=True)
               .agg(folds=('fold','size'), valid_silhouette_folds=('validation_silhouette','count'),
                    silhouette_mean=('validation_silhouette','mean'),
                    silhouette_sd=('validation_silhouette','std'),
                    train_inertia_mean=('train_inertia_per_row','mean'),
                    validation_inertia_mean=('validation_inertia_per_row','mean'),
                    min_train_share=('train_min_share','min'),
                    min_validation_share=('validation_min_share','min'),
                    min_train_occupied=('train_occupied','min'),
                    min_validation_occupied=('validation_occupied','min'),
                    seed_ari_mean=('seed_ari_mean','mean'),
                    worst_seed_ari=('seed_ari_min','min')).reset_index())
    summary['eligible'] = (
        summary['valid_silhouette_folds'].eq(summary['folds']) &
        summary['min_train_occupied'].eq(summary['k']) &
        summary['min_validation_occupied'].eq(summary['k']) &
        summary['min_train_share'].ge(MIN_CLUSTER_SHARE) &
        summary['min_validation_share'].ge(MIN_CLUSTER_SHARE) &
        summary['seed_ari_mean'].ge(MIN_SEED_ARI)
    )
    return summary


def select_candidate(summary: pd.DataFrame, feature_set: str = 'A') -> pd.Series:
    """Within one feature space only: eligible candidates, near-best silhouette, smallest k."""
    candidates = summary.loc[(summary['feature_set']==feature_set) & summary['eligible']].copy()
    if candidates.empty:
        raise ValueError(f'No eligible candidate for Model {feature_set}; review results, do not force selection.')
    best = candidates['silhouette_mean'].max()
    return candidates.loc[candidates['silhouette_mean'].ge(best - SILHOUETTE_TOLERANCE)].sort_values('k').iloc[0].copy()


def fit_development_clustering(data: FeatureData, split: ParticipantSplit, k: int,
                               random_state: int = RANDOM_STATE) -> Pipeline:
    """Refit a selected configuration on all development rows only."""
    # Trigger the exact membership/alignment guard without fitting anything.
    next(iter_development_folds(data, split))
    return make_clustering_pipeline(k, random_state).fit(data.X)


def cluster_profiles(pipeline: Pipeline, data: FeatureData,
                     development_df: pd.DataFrame) -> pd.DataFrame:
    """Original-unit means and participant support, including post-hoc unused features."""
    expected = development_df[['participant_id','date']].reset_index(drop=True)
    if not expected.equals(data.metadata):
        raise ValueError('Profile rows and metadata are not aligned.')
    if not development_df[list(data.X.columns)].reset_index(drop=True).equals(data.X):
        raise ValueError('Profile features and model inputs are not aligned.')
    labels = pipeline.predict(data.X)
    k = pipeline.named_steps['model'].n_clusters
    frame = development_df.copy().assign(cluster=labels)
    fields = get_feature_columns('B')
    means = frame.groupby('cluster')[fields].mean().reindex(range(k))
    means.insert(0, 'participants', frame.groupby('cluster')['participant_id'].nunique().reindex(range(k), fill_value=0))
    means.insert(0, 'share', cluster_counts(labels,k)/len(labels))
    means.insert(0, 'observations', cluster_counts(labels,k))
    return means.reset_index()


def original_centroids(pipeline: Pipeline, feature_columns: list[str]) -> pd.DataFrame:
    scaler, model = pipeline.named_steps['scaler'], pipeline.named_steps['model']
    if list(scaler.feature_names_in_) != list(feature_columns):
        raise ValueError('Centroid columns do not match fitted feature order.')
    return pd.DataFrame(scaler.inverse_transform(model.cluster_centers_), columns=feature_columns).rename_axis('cluster').reset_index()
