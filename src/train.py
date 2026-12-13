"""Train the selected primary pipelines, verify round-trip, publish a local model bundle."""
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
import json
import os
import tempfile
import joblib
import numpy as np
import pandas as pd
from src.config import (PROCESSED_DATA_FILE, PARTICIPANT_SPLIT_FILE, REPORTS_DIR, MODELS_DIR,
                        BASIC_FEATURES, RANDOM_STATE)
from src.preprocessing import load_processed_dataset, load_participant_split, split_dataset, prepare_feature_data
from src.clustering import fit_development_clustering, cluster_profiles, select_candidate
from src.anomaly_detection import (fit_development_anomaly, score_observations, load_fold_manifest,
                                   manifest_folds, N_ESTIMATORS, MAX_SAMPLES)
from src.personal_baseline import BaselineConfig, MAD_SCALE
from src.inference import (MODEL_FILES, METADATA_FILE, SCHEMA_VERSION, ZERO_MAD_POLICY,
                           sha256_file, runtime_versions, load_model_artifacts)


@dataclass(frozen=True)
class TrainingPlan:
    k: int
    contamination: float
    random_state: int
    personal: BaselineConfig


def load_training_plan(reports_dir, dataset_path, split_path, data, split):
    """Read exact selection schemas; verify saved fold provenance and selection consistency."""
    root = Path(reports_dir)
    paths = {'clustering_selection': root/'clustering/selection.json',
             'clustering_candidates': root/'clustering/candidate_summary.csv',
             'fold_manifest': root/'clustering/fold_manifest.json',
             'anomaly_selection': root/'anomaly/selection.json',
             'personal_selection': root/'personal_baseline/selection.json'}
    c = json.loads(paths['clustering_selection'].read_text(encoding='utf-8'))
    a = json.loads(paths['anomaly_selection'].read_text(encoding='utf-8'))
    p = json.loads(paths['personal_selection'].read_text(encoding='utf-8'))
    manifest = load_fold_manifest(paths['fold_manifest'], split_path)
    list(manifest_folds(data, split, manifest))
    hashes = {k: sha256_file(v) for k,v in paths.items()}
    for key, value in {'dataset_sha256': sha256_file(dataset_path), 'split_sha256': sha256_file(split_path),
                       'fold_manifest_sha256': hashes['fold_manifest']}.items():
        if p[key] != value:
            raise ValueError(f'Personal selection {key} mismatch.')
    candidates = pd.read_csv(paths['clustering_candidates'])
    if len(candidates) != 21 or candidates.duplicated(['feature_set','k']).any() or set(zip(candidates.feature_set, candidates.k)) != {(f,k) for f in 'ABC' for k in range(2,9)}:
        raise ValueError('Expected the complete Task 3.2 candidate grid.')
    if not pd.api.types.is_bool_dtype(candidates.eligible):
        raise ValueError('Invalid clustering eligibility column.')
    if set(c) != set('ABC') or any(type(c[f]) is not int or c[f] != int(select_candidate(candidates, f).k) for f in 'ABC'):
        raise ValueError('Clustering selection disagrees with candidate summary.')
    if (a['primary_feature_set'] != 'A' or a['random_state'] != RANDOM_STATE or
        a['n_estimators'] != N_ESTIMATORS or a['max_samples'] != MAX_SAMPLES or
        type(a['contamination']) not in (int,float) or a['contamination'] not in (0.02,0.05,0.10)):
        raise ValueError('Unsupported Isolation Forest selection.')
    if p['population_comparison'] != a or p['features'] != list(BASIC_FEATURES) or p['scale'] != MAD_SCALE or p['zero_mad_policy'] != ZERO_MAD_POLICY:
        raise ValueError('Personal selection disagrees with the verified scoring policy.')
    # Pin Task 3.5 checkpoint. Changes belong to a documented later evaluation task.
    personal = BaselineConfig(**p['config'])
    plan = TrainingPlan(c['A'], float(a['contamination']), RANDOM_STATE, personal)
    if plan != TrainingPlan(4, .05, 42, BaselineConfig(14,30,60,3.5)):
        raise ValueError('Selections differ from the approved Task 3.5 checkpoint.')
    return plan, hashes


def descriptive_cluster_label(z):
    """Labels reflect centroid contrast, not numeric cluster identity or medical status."""
    names = ('activity', 'sleep score', 'stress')
    parts = [('higher ' if v >= .5 else 'lower ') + n for n,v in zip(names,z) if abs(v) >= .5]
    return ', '.join(parts).capitalize() + ' days' if parts else 'Near-average profile days'


def fit_population_models(development_df, split, plan):
    data = prepare_feature_data(development_df, 'A')
    clustering = fit_development_clustering(data, split, plan.k, plan.random_state)
    anomaly = fit_development_anomaly(data, split, plan.contamination, plan.random_state)
    return data, clustering, anomaly


def _write_json(path, value):
    Path(path).write_text(json.dumps(value, indent=2, allow_nan=False)+'\n', encoding='utf-8')


def train_and_save(dataset_path=PROCESSED_DATA_FILE, split_path=PARTICIPANT_SPLIT_FILE,
                   reports_dir=REPORTS_DIR, models_dir=MODELS_DIR):
    """Train on development only. Stage and verify artifacts before publishing metadata last."""
    df = load_processed_dataset(dataset_path)
    split = load_participant_split(df, dataset_path, split_path)
    dev, held = split_dataset(df, split)
    data = prepare_feature_data(dev, 'A')
    plan, source_hashes = load_training_plan(reports_dir,dataset_path,split_path,data,split)
    data, clustering, anomaly = fit_population_models(dev,split,plan)
    X = data.X
    profiles = cluster_profiles(clustering, data, dev)
    centers = clustering.named_steps['model'].cluster_centers_
    profiles['label'] = [descriptive_cluster_label(centers[int(c)]) for c in profiles.cluster]
    scores = score_observations(anomaly,X)
    m = dict(schema_version=SCHEMA_VERSION, created_utc=datetime.now(timezone.utc).isoformat(),
             versions=runtime_versions(), feature_set='A', feature_columns=list(BASIC_FEATURES),
             training=dict(partition='development_only', observations=len(dev), participants=dev.participant_id.nunique(),
                           held_out_observations=len(held), held_out_participants=held.participant_id.nunique(),
                           held_out_scored=False, dataset_sha256=split.dataset_sha256, split_sha256=sha256_file(split_path)),
             source_sha256=source_hashes,
             clustering=dict(n_clusters=plan.k, random_state=plan.random_state, n_init=20, max_iter=300,
                             algorithm='lloyd', label_rule='absolute standardized centroid >= 0.5; descriptive only',
                             profiles=profiles.to_dict('records'),
                             original_centroids=clustering.named_steps['scaler'].inverse_transform(centers).tolist()),
             anomaly=dict(contamination=plan.contamination, random_state=plan.random_state,
                          n_estimators=N_ESTIMATORS, max_samples=MAX_SAMPLES,
                          threshold=float(-anomaly.named_steps['model'].offset_),
                          score_direction='higher means more unusual; not probability',
                          development_flags=int(scores.is_anomaly.sum()), provisional=True),
             personal_baseline=dict(config=asdict(plan.personal), features=list(BASIC_FEATURES), scale=MAD_SCALE,
                                    zero_mad_policy=ZERO_MAD_POLICY, provisional=True),
             artifacts={})
    root = Path(models_dir)
    root.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.staging-', dir=root) as tmp:
        stage = Path(tmp)
        for kind, pipe in [('clustering',clustering),('anomaly',anomaly)]:
            filename = MODEL_FILES[kind]
            joblib.dump(pipe,stage/filename,compress=3)
            m['artifacts'][kind] = dict(filename=filename, sha256=sha256_file(stage/filename))
        _write_json(stage/METADATA_FILE,m)
        loaded = load_model_artifacts(stage)
        reloaded = score_observations(loaded.anomaly,X)
        np.testing.assert_array_equal(clustering.predict(X),loaded.clustering.predict(X))
        np.testing.assert_array_equal(scores.is_anomaly.to_numpy(),reloaded.is_anomaly.to_numpy())
        np.testing.assert_allclose(scores[['anomaly_score','decision_function']],reloaded[['anomaly_score','decision_function']],rtol=0,atol=1e-12)
        m['round_trip'] = dict(development_rows=len(X), cluster_labels_equal=True, anomaly_flags_equal=True,
                               max_score_difference=float(np.max(np.abs(scores.anomaly_score-reloaded.anomaly_score))),
                               max_decision_difference=float(np.max(np.abs(scores.decision_function-reloaded.decision_function))))
        _write_json(stage/METADATA_FILE,m)
        # Per-file replace only, not a transactional multi-file update. Stop readers while retraining.
        for filename in [*MODEL_FILES.values(),METADATA_FILE]:
            os.replace(stage/filename,root/filename)
    return m


def main():
    m = train_and_save()
    print(json.dumps({k:m[k] for k in ('training','clustering','anomaly','personal_baseline','round_trip')},indent=2))
    print(f'Verified model artifacts saved to {MODELS_DIR}')


if __name__ == '__main__':
    main()
