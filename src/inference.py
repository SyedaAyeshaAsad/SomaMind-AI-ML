"""Load trusted, locally generated SomaMind artifacts; score without fitting."""
from dataclasses import dataclass
from pathlib import Path
from collections.abc import Mapping
import hashlib
import json
import platform
import joblib
import numpy as np
import pandas as pd
import scipy
import sklearn
from sklearn.cluster import KMeans
from sklearn.ensemble import IsolationForest
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.utils.validation import check_is_fitted
from src.config import BASIC_FEATURES, KEY_COLUMNS, MODELS_DIR
from src.anomaly_detection import score_observations
from src.personal_baseline import BaselineConfig, MAD_SCALE, score_personal_day, summarize_personal_days

SCHEMA_VERSION = 1
MODEL_FILES = {'clustering': 'clustering_pipeline.joblib', 'anomaly': 'anomaly_pipeline.joblib'}
METADATA_FILE = 'model_metadata.json'
ZERO_MAD_POLICY = 'equal: score 0, not flagged; changed: undefined, flag unavailable'


def sha256_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def runtime_versions():
    return dict(python=platform.python_version(), numpy=np.__version__, pandas=pd.__version__,
                scikit_learn=sklearn.__version__, scipy=scipy.__version__, joblib=joblib.__version__)


@dataclass(frozen=True)
class ModelArtifacts:
    clustering: Pipeline
    anomaly: Pipeline
    metadata: dict
    baseline_config: BaselineConfig


def _validate_pipeline(pipeline, kind, metadata):
    if not isinstance(pipeline, Pipeline) or list(pipeline.named_steps) != ['scaler', 'model']:
        raise ValueError(f'Invalid {kind} pipeline structure.')
    scaler, model = pipeline.named_steps['scaler'], pipeline.named_steps['model']
    expected = KMeans if kind == 'clustering' else IsolationForest
    if not isinstance(scaler, StandardScaler) or not isinstance(model, expected):
        raise ValueError(f'Invalid {kind} estimator types.')
    check_is_fitted(scaler)
    check_is_fitted(model)
    if list(scaler.feature_names_in_) != list(metadata['feature_columns']):
        raise ValueError(f'{kind}: fitted feature order mismatch.')
    rows = metadata['training']['observations']
    if (np.asarray(scaler.n_samples_seen_) != rows).any() or model.n_features_in_ != len(BASIC_FEATURES):
        raise ValueError(f'{kind}: training dimensions mismatch.')
    config = metadata[kind]
    for key in ('random_state', 'n_clusters', 'n_init', 'max_iter', 'algorithm', 'contamination', 'n_estimators', 'max_samples'):
        if key in config and model.get_params()[key] != config[key]:
            raise ValueError(f'{kind}: fitted parameter {key} mismatch.')
    if kind == 'anomaly' and not np.isclose(-model.offset_, config['threshold'], rtol=0, atol=1e-12):
        raise ValueError('Anomaly threshold mismatch.')
    if kind == 'clustering':
        profiles = config['profiles']
        if sorted(p['cluster'] for p in profiles) != list(range(model.n_clusters)) or sum(p['observations'] for p in profiles) != rows:
            raise ValueError('Invalid cluster profiles.')
        centers = scaler.inverse_transform(model.cluster_centers_)
        if not np.allclose(centers, config['original_centroids'], rtol=0, atol=1e-9):
            raise ValueError('Saved centroids disagree with fitted model.')


def load_model_artifacts(models_dir=MODELS_DIR):
    """Only load files produced by your own trusted training run. Hashes are not authentication."""
    root = Path(models_dir)
    m = json.loads((root / METADATA_FILE).read_text(encoding='utf-8'))
    if m.get('schema_version') != SCHEMA_VERSION or m.get('feature_set') != 'A' or m.get('feature_columns') != list(BASIC_FEATURES):
        raise ValueError('Unsupported metadata schema or feature order.')
    # if m.get('versions') != runtime_versions(): 
    #     raise ValueError('Runtime versions differ from training; use the training environment or retrain.')
    if m['training']['partition'] != 'development_only' or m['training']['observations'] < 1:
        raise ValueError('Invalid training provenance.')
    p = m['personal_baseline']
    if p['features'] != list(BASIC_FEATURES) or p['scale'] != MAD_SCALE or p['zero_mad_policy'] != ZERO_MAD_POLICY:
        raise ValueError('Unsupported personal baseline policy.')
    baseline = BaselineConfig(**p['config'])
    # Verify both hashes BEFORE unpickling either file; never load untrusted files.
    for kind, filename in MODEL_FILES.items():
        entry = m['artifacts'][kind]
        if entry['filename'] != filename or sha256_file(root / filename) != entry['sha256']:
            raise ValueError(f'{kind}: artifact fingerprint mismatch.')
    pipelines = {k: joblib.load(root / v) for k, v in MODEL_FILES.items()}
    for kind, pipe in pipelines.items():
        _validate_pipeline(pipe, kind, m)
    return ModelArtifacts(pipelines['clustering'], pipelines['anomaly'], m, baseline)


def _current_frame(current):
    if not isinstance(current, (Mapping, pd.Series)):
        raise ValueError('Current observation must be a mapping or Series.')
    keys = KEY_COLUMNS + list(BASIC_FEATURES)
    if not set(keys) <= set(current.keys()):
        raise ValueError('Missing current observation fields.')
    row = {k: current[k] for k in keys}
    if isinstance(row['date'], (int, float, bool, np.number)):
        raise ValueError('Use a calendar date, not a numeric timestamp.')
    try:
        row['date'] = pd.Timestamp(row['date'])
    except (ValueError, TypeError) as e:
        raise ValueError('Invalid observation date.') from e
    if pd.isna(row['date']) or row['date'].tz is not None or row['date'] != row['date'].normalize():
        raise ValueError('Use a timezone-naive calendar date.')
    return pd.DataFrame([row])


def empty_history():
    return pd.DataFrame({'participant_id': pd.Series(dtype='string'), 'date': pd.Series(dtype='datetime64[ns]'),
                         **{f: pd.Series(dtype='float64') for f in BASIC_FEATURES}})


def analyze_observation(current_observation, personal_history, model_artifacts):
    """Input is already eligible daily data; upstream must verify source coverage and ambiguity.

    Return native dicts plus personal feature DataFrame; unavailable personal result stays None.
    No training, no writes, and no inferred medical meaning.
    """
    row = _current_frame(current_observation)
    history = empty_history() if personal_history is None else personal_history
    # Existing personal scorer validates numeric domains, participant keys and chronological dates.
    personal = score_personal_day(row.iloc[0], history, model_artifacts.baseline_config)
    day = summarize_personal_days(personal).iloc[0]
    X = row[model_artifacts.metadata['feature_columns']]
    label = int(model_artifacts.clustering.predict(X)[0])
    profile = next(p for p in model_artifacts.metadata['clustering']['profiles'] if p['cluster'] == label)
    anomaly = score_observations(model_artifacts.anomaly, X).iloc[0]
    return {'participant_id': str(row.iloc[0]['participant_id']), 'date': row.iloc[0]['date'],
            'cluster': label, 'cluster_label': profile['label'],
            'population_anomaly_score': float(anomaly['anomaly_score']),
            'population_decision_function': float(anomaly['decision_function']),
            'population_threshold': float(model_artifacts.metadata['anomaly']['threshold']),
            'population_flag': bool(anomaly['is_anomaly']),
            'personal_status': str(day['status']),
            'personal_flag': None if pd.isna(day['personal_flag']) else bool(day['personal_flag']),
            'history_count': int(day['history_count']), 'personal_features': personal}
