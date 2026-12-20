"""Explicit, narrow Task 4.4 PC migration exception; no held-out scoring."""
import json
from pathlib import Path
from src.final_evaluation_freeze import build_freeze, sha, write_freeze

FREEZE_SHA = 'c316c1ba79fed32c963102bfd2ca5a5078d4cb41fcb86c7abea38124c1643d24'
OLD = dict(python='3.13.1', numpy='2.5.4', pandas='3.1.1',
           scikit_learn='1.9.1', scipy='1.18.1', joblib='1.6.0')
NEW = {**OLD, 'python':'3.14.0', 'numpy':'2.5.5'}

def check_migration(freeze_path, *args):
    """Check original freeze bytes and every frozen non-runtime input again."""
    if sha(freeze_path) != FREEZE_SHA:
        raise ValueError('Original freeze digest changed.')
    frozen = json.loads(Path(freeze_path).read_text(encoding='utf-8'))
    fresh = build_freeze(*args)
    if {k:v for k,v in frozen.items() if k != 'runtime'} != {k:v for k,v in fresh.items() if k != 'runtime'}:
        raise ValueError('Frozen checkpoint changed.')
    r = fresh['runtime']
    if r['reviewed_training'] != OLD or r['local_metadata'] != OLD or r['current'] != NEW:
        raise ValueError('Runtime differs from the specifically acknowledged PC migration.')
    if frozen['runtime']['current'] != NEW or frozen['held_out_scored'] or frozen['held_out_authorized']:
        raise ValueError('Unexpected original freeze state.')
    return fresh

def check_development(freeze_path, dataset_path, split_path, reports_dir, models_dir, src_dir):
    """Load verified trusted local models; reproduce saved development aggregates."""
    # Hash checks MUST precede deserialization. Use only your own trusted joblib files.
    fresh = check_migration(freeze_path, dataset_path, split_path, reports_dir, models_dir, src_dir)
    import joblib
    import numpy as np
    import pandas as pd
    from src.inference import (MODEL_FILES, METADATA_FILE, _validate_pipeline,
                               ModelArtifacts)
    from src.personal_baseline import BaselineConfig
    from src.preprocessing import (load_processed_dataset, load_participant_split,
                                    split_dataset, prepare_feature_data)
    from src.clustering_evaluation import internal_metrics
    from src.anomaly_detection import score_observations
    root = Path(models_dir)
    metadata = json.loads((root / METADATA_FILE).read_text(encoding='utf-8'))
    # Same metadata and serialized objects already pinned by check_migration.
    pipelines = {k:joblib.load(root / name) for k,name in MODEL_FILES.items()}
    for k,p in pipelines.items():
        _validate_pipeline(p,k,metadata)
    artifacts = ModelArtifacts(pipelines['clustering'],pipelines['anomaly'],metadata,
                               BaselineConfig(**metadata['personal_baseline']['config']))
    df = load_processed_dataset(dataset_path)
    split = load_participant_split(df,dataset_path,split_path)
    dev,held = split_dataset(df,split)
    if (len(dev),dev.participant_id.nunique(),len(held),held.participant_id.nunique()) != (782,25,268,7):
        raise ValueError('Unexpected split dimensions.')
    if set(dev.participant_id) != set(split.development_ids):
        raise ValueError('Unexpected development membership.')
    del held,df
    X = prepare_feature_data(dev,'A').X
    metrics,labels,_ = internal_metrics(artifacts.clustering,X)
    counts = np.bincount(labels,minlength=4)
    expected_counts = [p['observations'] for p in sorted(metadata['clustering']['profiles'],key=lambda p:p['cluster'])]
    np.testing.assert_array_equal(counts,expected_counts)
    for profile in metadata['clustering']['profiles']:
        cluster = X.iloc[np.flatnonzero(labels==profile['cluster'])]
        np.testing.assert_allclose(cluster.mean().to_numpy(),[profile[c] for c in X.columns],rtol=1e-10,atol=1e-8)
    # The 480-minute row is the frozen development model on the full development sample.
    ref = pd.read_csv(Path(reports_dir)/'clustering_evaluation/coverage_sensitivity.csv')
    ref = ref.loc[ref.minimum_recorded_minutes.eq(480)]
    if len(ref)!=1:
        raise ValueError('Missing reference coverage row.')
    for key in ('silhouette','negative_share','davies_bouldin','calinski_harabasz','inertia_per_row'):
        np.testing.assert_allclose(metrics[key],ref.iloc[0][key],rtol=1e-8,atol=1e-10)
    score = score_observations(artifacts.anomaly,X)
    if not np.isfinite(score[['anomaly_score','decision_function']].to_numpy()).all():
        raise ValueError('Nonfinite anomaly scores.')
    n_flags = int(score.is_anomaly.sum())
    if n_flags != metadata['anomaly']['development_flags']:
        raise ValueError('Development anomaly count changed.')
    np.testing.assert_allclose(score.anomaly_score.to_numpy()+score.decision_function.to_numpy(),
                               metadata['anomaly']['threshold'],rtol=0,atol=1e-12)
    # Re-check all frozen files after the smoke test before publishing.
    check_migration(freeze_path,dataset_path,split_path,reports_dir,models_dir,src_dir)
    result = dict(task='4.4',freeze_sha256=FREEZE_SHA,compatibility_source_sha256=sha(__file__),
                  original_runtime=OLD,current_runtime=NEW,development_rows=len(X),
                  cluster_counts=counts.tolist(), silhouette=metrics['silhouette'],
                  inertia_per_row=metrics['inertia_per_row'],development_anomaly_flags=n_flags,
                  checks_passed=True,held_out_scored=False,model_fitted=False,
                  limitations='Aggregate development checks, not proof of bit-identical individual predictions.')
    return artifacts,result

def main():
    from src.config import PROCESSED_DATA_FILE,PARTICIPANT_SPLIT_FILE,REPORTS_DIR,MODELS_DIR
    folder=Path(REPORTS_DIR)/'final_evaluation'
    _,receipt=check_development(folder/'evaluation_freeze.json',PROCESSED_DATA_FILE,
          PARTICIPANT_SPLIT_FILE,REPORTS_DIR,MODELS_DIR,Path(__file__).resolve().parent)
    target=folder/'runtime_compatibility.json'
    write_freeze(target,receipt)
    print(json.dumps(receipt,indent=2))
    print('Migration compatibility checks: PASS; held-out observations scored: 0')

if __name__=='__main__':
    main()
