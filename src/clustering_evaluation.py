"""Task 4.1: descriptive, development-only evaluation of frozen K-Means models."""
from itertools import combinations
import numpy as np
import pandas as pd
from scipy.optimize import linear_sum_assignment
from scipy.spatial.distance import cdist
from sklearn.metrics import (adjusted_rand_score, silhouette_samples,
                             davies_bouldin_score, calinski_harabasz_score)
from threadpoolctl import threadpool_limits
from src.preprocessing import prepare_feature_data
from src.clustering import make_clustering_pipeline, cluster_counts, cluster_profiles
from src.anomaly_detection import manifest_folds

CONFIGURATIONS = {'A': 4, 'B': 2, 'C': 2}
SEEDS = (42, 43, 44)
COVERAGE_THRESHOLDS = (480, 600, 720)


def internal_metrics(pipe, X):
    """Metrics in the fitted scaler space; inertia is mean squared assigned distance."""
    labels = pipe.predict(X)
    z = pipe.named_steps['scaler'].transform(X)
    k = pipe.named_steps['model'].n_clusters
    counts = cluster_counts(labels, k)
    occupied = int(np.count_nonzero(counts))
    sil = np.full(len(X), np.nan)
    db = ch = np.nan
    if 2 <= occupied < len(X):
        sil = silhouette_samples(z, labels)
        db = davies_bouldin_score(z, labels)
        ch = calinski_harabasz_score(z, labels)
    distances = pipe.transform(X)
    metrics = dict(rows=len(X), occupied=occupied, min_share=counts.min()/len(X),
                   silhouette=float(sil.mean()), negative_share=float((sil < 0).mean()) if np.isfinite(sil).all() else np.nan,
                   davies_bouldin=db, calinski_harabasz=ch,
                   inertia_per_row=float(np.square(distances[np.arange(len(X)), labels]).mean()))
    return metrics, labels, sil


def align_centroids(reference, candidate):
    """Map candidate cluster IDs to reference IDs using Hungarian matching."""
    rs, rm = reference.named_steps['scaler'], reference.named_steps['model']
    cs, cm = candidate.named_steps['scaler'], candidate.named_steps['model']
    if list(rs.feature_names_in_) != list(cs.feature_names_in_) or rm.n_clusters != cm.n_clusters:
        raise ValueError('Alignment requires identical fitted columns and k.')
    raw = cs.inverse_transform(cm.cluster_centers_)
    transformed = rs.transform(pd.DataFrame(raw, columns=rs.feature_names_in_))
    distances = cdist(rm.cluster_centers_, transformed)
    r, c = linear_sum_assignment(distances)
    mapping = dict(zip(c.tolist(), r.tolist()))
    return mapping, pd.DataFrame({'reference_cluster': r, 'candidate_cluster': c,
                                  'centroid_shift': distances[r, c]})


def _mapped(labels, mapping):
    return np.array([mapping[int(v)] for v in labels], dtype=int)


def silhouette_distribution(values):
    values = np.asarray(values, dtype=float)
    values = values[np.isfinite(values)]
    out = {'defined_rows': len(values), 'mean': np.nan, 'negative_share': np.nan}
    out.update({f'q{q}': np.nan for q in (10,25,50,75,90)})
    if len(values):
        out.update(mean=values.mean(), negative_share=(values < 0).mean())
        out.update({f'q{q}': np.percentile(values,q) for q in (10,25,50,75,90)})
    return out


def _check_keys(metadata, labels, k):
    labels = np.asarray(labels)
    if len(metadata) != len(labels):
        raise ValueError('Metadata and labels must be aligned.')
    cluster_counts(labels, k)
    if metadata[['participant_id','date']].isna().any().any() or metadata.duplicated(['participant_id','date']).any():
        raise ValueError('Missing or duplicate participant-day keys.')
    return labels


def participant_representation(metadata, labels, k):
    """Aggregate representation; participant-by-cluster counts are private."""
    labels = _check_keys(metadata, labels, k)
    tab = pd.crosstab(metadata.participant_id.to_numpy(), labels).reindex(columns=range(k), fill_value=0)
    within = tab.div(tab.sum(axis=1), axis=0)
    rows = []
    for c in range(k):
        n = int(tab[c].sum())
        weights = tab[c]/n if n else pd.Series(dtype=float)
        rows.append(dict(cluster=c, observations=n, participants=int((tab[c]>0).sum()),
                         pooled_share=n/len(labels), equal_participant_share=within[c].mean(),
                         largest_participant_share=weights.max() if n else np.nan,
                         effective_participants=1/weights.pow(2).sum() if n else np.nan))
    return pd.DataFrame(rows), tab


def transition_counts(metadata, labels, k):
    """Only exactly consecutive calendar days for the same participant."""
    labels = _check_keys(metadata, labels, k)
    df = metadata[['participant_id','date']].copy().assign(cluster=labels)
    df['date'] = pd.to_datetime(df.date)
    if df.duplicated(['participant_id','date']).any():
        raise ValueError('Duplicate normalized keys.')
    if df.date.dt.tz is not None or not df.date.eq(df.date.dt.normalize()).all():
        raise ValueError('Expected timezone-naive calendar dates.')
    matrix = np.zeros((k,k), dtype=int)
    gaps = 0
    personal = []
    for _, group in df.sort_values('date').groupby('participant_id'):
        delta = group.date.diff().dt.days.to_numpy()[1:]
        a, b = group.cluster.to_numpy()[:-1], group.cluster.to_numpy()[1:]
        valid = delta == 1
        gaps += int((~valid).sum())
        np.add.at(matrix, (a[valid], b[valid]), 1)
        if valid.any():
            personal.append(float((a[valid] != b[valid]).mean()))
    total = int(matrix.sum())
    same = int(np.trace(matrix))
    info = dict(adjacent_pairs=total, skipped_gap_pairs=gaps, same=same, changed=total-same,
                changed_share=(total-same)/total if total else np.nan,
                participants_with_adjacent_pairs=len(personal),
                equal_participant_changed_share=np.mean(personal) if personal else np.nan)
    counts = pd.DataFrame(matrix, index=pd.Index(range(k), name='from_cluster'), columns=range(k))
    probabilities = counts.div(counts.sum(axis=1).replace(0,np.nan), axis=0)
    return counts, probabilities, info


def _profiles(X, metadata, labels, k):
    f = X.reset_index(drop=True).copy()
    f['cluster'] = labels
    f['participant_id'] = metadata.participant_id.to_numpy()
    g = f.groupby('cluster')
    p = g[list(X.columns)].mean().reindex(range(k))
    p.insert(0,'participants',g.participant_id.nunique().reindex(range(k),fill_value=0))
    p.insert(0,'observations',cluster_counts(labels,k))
    return p.rename_axis('cluster').reset_index()


def evaluate_development(development_df, split, manifest, primary_reference):
    """Keep A frozen; fit B/C and fold/coverage sensitivity models only on development.
    
    Reference agreement and all-development anchor ARIs are descriptive, not independent
    validation. Validation internal metrics use each training-fold scaler.
    """
    primary = prepare_feature_data(development_df, 'A')
    folds = manifest_folds(primary, split, manifest)  # fail before any fitting/prediction
    ref_s, ref_m = primary_reference.named_steps['scaler'], primary_reference.named_steps['model']
    if (list(ref_s.feature_names_in_) != list(primary.X.columns)
        or np.any(np.asarray(ref_s.n_samples_seen_) != len(primary.X))
        or any(ref_m.get_params()[p] != v for p,v in dict(n_clusters=4,random_state=42,n_init=20,max_iter=300,algorithm='lloyd').items())):
        raise ValueError('Primary model differs from frozen checkpoint.')
    if not np.allclose(ref_s.mean_, primary.X.mean().to_numpy(), rtol=0, atol=1e-8):
        raise ValueError('Primary scaler means disagree with development data.')
    if manifest.get('seeds') != list(SEEDS) or manifest.get('n_init') != 20:
        raise ValueError('Manifest configuration differs from frozen checkpoint.')
    references, fold_rows, pairs, shifts, profiles, dist = [],[],[],[],[],[]
    ref_labels = {}
    with threadpool_limits(limits=1):
        for name,k in CONFIGURATIONS.items():
            data = prepare_feature_data(development_df,name)
            if not data.metadata.equals(primary.metadata):
                raise ValueError('Feature sets must share the same ordered participant-days.')
            X = data.X
            reference = primary_reference if name=='A' else make_clustering_pipeline(k,42).fit(X)
            met, labels, sil = internal_metrics(reference,X)
            references.append(dict(feature_set=name,k=k,**met))
            ref_labels[name] = labels
            for c in range(k):
                dist.append(dict(feature_set=name,scope='reference',fold=0,cluster=c,
                                 observations=int((labels==c).sum()),**silhouette_distribution(sil[labels==c])))
            anchors = []
            for fold,(tr,va) in enumerate(folds,1):
                Xtr, Xva = X.iloc[tr], X.iloc[va]
                candidate = make_clustering_pipeline(k,42).fit(Xtr)
                m, pred, s = internal_metrics(candidate,Xva)
                mapping, shift = align_centroids(reference,candidate)
                aligned = _mapped(pred,mapping)
                seed_preds = [pred]+[make_clustering_pipeline(k,seed).fit(Xtr).predict(Xva) for seed in SEEDS[1:]]
                seed_ari = [adjusted_rand_score(a,b) for a,b in combinations(seed_preds,2)]
                fold_rows.append(dict(feature_set=name,fold=fold,k=k,training_rows=len(tr),
                    validation_rows=len(va),training_participants=data.groups.iloc[tr].nunique(),
                    validation_participants=data.groups.iloc[va].nunique(),**m,
                    reference_ari=adjusted_rand_score(labels[va],pred),
                    reference_agreement=np.mean(labels[va]==aligned),seed_ari_mean=np.mean(seed_ari),seed_ari_min=min(seed_ari)))
                anchors.append(candidate.predict(X))
                shifts.append(shift.assign(feature_set=name,fold=fold))
                profiles.append(_profiles(Xva,data.metadata.iloc[va],aligned,k).assign(feature_set=name,fold=fold))
                for c in range(k):
                    dist.append(dict(feature_set=name,scope='validation',fold=fold,cluster=c,
                        observations=int((aligned==c).sum()),**silhouette_distribution(s[aligned==c])))
            for (i,a),(j,b) in combinations(enumerate(anchors,1),2):
                pairs.append(dict(feature_set=name,fold_a=i,fold_b=j,anchor_rows=len(X),ari=adjusted_rand_score(a,b)))
        labels=ref_labels['A']
        rep, private=participant_representation(primary.metadata,labels,4)
        counts,probs,summary=transition_counts(primary.metadata,labels,4)
        summary.update(multiple_cluster_participants=int((private.gt(0).sum(axis=1)>1).sum()),
                       represented_participants=len(private))
        coverage, cov_shifts, cov_profiles = [],[],[]
        for threshold in COVERAGE_THRESHOLDS:
            keep = development_df.recorded_activity_minutes.to_numpy() >= threshold
            X = primary.X.iloc[np.flatnonzero(keep)]
            md = primary.metadata.iloc[np.flatnonzero(keep)]
            if len(X)<5:
                raise ValueError('Insufficient coverage-qualified days for frozen k=4.')
            candidate = primary_reference if keep.all() else make_clustering_pipeline(4,42).fit(X)
            met,pred,_=internal_metrics(candidate,X)
            mapping, shift=align_centroids(primary_reference,candidate)
            aligned=_mapped(pred,mapping)
            coverage.append(dict(minimum_recorded_minutes=threshold,participants=md.participant_id.nunique(),
              retained_share=keep.mean(),ari=adjusted_rand_score(labels[keep],pred),
              aligned_agreement=np.mean(labels[keep]==aligned),max_centroid_shift=shift.centroid_shift.max(),**met))
            cov_shifts.append(shift.assign(minimum_recorded_minutes=threshold))
            cov_profiles.append(_profiles(X,md,aligned,4).assign(minimum_recorded_minutes=threshold))
        agreement=[dict(feature_set_a=a,feature_set_b=b,rows=len(labels),ari=adjusted_rand_score(ref_labels[a],ref_labels[b]))
                   for a,b in combinations(CONFIGURATIONS,2)]
    return dict(reference_metrics=pd.DataFrame(references),fold_metrics=pd.DataFrame(fold_rows),
        fold_pairwise_ari=pd.DataFrame(pairs),centroid_shifts=pd.concat(shifts,ignore_index=True),
        validation_profiles=pd.concat(profiles,ignore_index=True),silhouette_by_cluster=pd.DataFrame(dist),
        participant_representation=rep,participant_cluster_counts=private,transition_counts=counts,
        transition_probabilities=probs,transition_summary=pd.DataFrame([summary]),
        coverage_sensitivity=pd.DataFrame(coverage),coverage_centroid_shifts=pd.concat(cov_shifts,ignore_index=True),
        coverage_profiles=pd.concat(cov_profiles,ignore_index=True),feature_set_agreement=pd.DataFrame(agreement),
        primary_profiles=cluster_profiles(primary_reference,primary,development_df))
