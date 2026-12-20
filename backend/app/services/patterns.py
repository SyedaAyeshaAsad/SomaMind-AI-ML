"""Read-only, frozen development aggregate. No data or estimator loading."""
import hashlib
import json
import math
from pathlib import Path
from ..schemas import PatternResponse

METADATA_SHA256 = '9f82fd5ad6bfee86446958c30c36b061a351ef56c3f56fa446d07b7fb1f573da'
FREEZE_SHA256 = 'c316c1ba79fed32c963102bfd2ca5a5078d4cb41fcb86c7abea38124c1643d24'
SNAPSHOT = Path(__file__).resolve().parents[1] / 'data' / 'development_patterns.json'
SNAPSHOT_SHA256 = 'a8be9deef78b9bee2b6767a335d8ac8c967da24e4183e044c8dff61898e355ed'
FEATURES = ('daily_steps', 'sleep_score', 'stress_score')
PROFILE_KEYS = ('cluster', 'label', 'observations', 'share', 'participants', *FEATURES)


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def validate_snapshot(data: dict) -> PatternResponse:
    result = PatternResponse.model_validate(data)
    if result.metadata_sha256 != METADATA_SHA256:
        raise ValueError('Unrecognized metadata fingerprint')
    if [p.cluster for p in result.profiles] != list(range(result.n_clusters)):
        raise ValueError('Expected ordered frozen cluster IDs')
    if sum(p.observations for p in result.profiles) != result.observations:
        raise ValueError('Inconsistent observation count')
    for p in result.profiles:
        if p.participants > min(result.participants, p.observations):
            raise ValueError('Inconsistent participant count')
        if not math.isclose(p.share, p.observations / result.observations, abs_tol=1e-12):
            raise ValueError('Inconsistent observation share')
    return result


def export_snapshot(metadata_bytes: bytes, freeze_bytes: bytes) -> bytes:
    """Reproducibly project only frozen, approved development aggregates."""
    if sha256(freeze_bytes) != FREEZE_SHA256:
        raise ValueError('Unexpected evaluation freeze')
    freeze = json.loads(freeze_bytes)
    if sha256(metadata_bytes) != METADATA_SHA256 or freeze['fingerprints']['model_metadata'] != METADATA_SHA256:
        raise ValueError('Metadata does not match frozen fingerprint')
    m = json.loads(metadata_bytes)
    training, clustering = m['training'], m['clustering']
    if (training['partition'] != 'development_only' or training['held_out_scored'] is not False
            or m['feature_set'] != 'A' or tuple(m['feature_columns']) != FEATURES
            or clustering['n_clusters'] != 4):
        raise ValueError('Unexpected development model')
    for p in clustering['profiles']:
        center = clustering['original_centroids'][p['cluster']]
        if not all(math.isclose(p[f], v, rel_tol=1e-12, abs_tol=1e-12) for f,v in zip(FEATURES, center, strict=True)):
            raise ValueError('Profile differs from frozen K-Means centroid')
    result = validate_snapshot({
        'source': training['partition'], 'algorithm': 'K-Means',
        'feature_set': m['feature_set'], 'feature_columns': m['feature_columns'],
        'observations': training['observations'], 'participants': training['participants'],
        'n_clusters': clustering['n_clusters'], 'metadata_sha256': METADATA_SHA256,
        'profiles': [{k: p[k] for k in PROFILE_KEYS} for p in clustering['profiles']],
    })
    return (json.dumps(result.model_dump(mode='json'), indent=2, sort_keys=True) + '\n').encode()


def load_patterns(path: Path = SNAPSHOT) -> PatternResponse:
    raw = path.read_bytes()
    if sha256(raw) != SNAPSHOT_SHA256:
        raise ValueError('Frozen display snapshot integrity check failed')
    return validate_snapshot(json.loads(raw))
