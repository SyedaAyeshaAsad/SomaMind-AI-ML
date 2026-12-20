"""Task 4.4: verify and freeze the reviewed checkpoint without fitting or scoring.

Only byte fingerprints and JSON metadata are read. No joblib deserialization.
The held-out CSV values and participant identifiers are never parsed.
"""
from pathlib import Path
import hashlib
import json
import platform
from importlib.metadata import version
import os
import tempfile

REVIEWED = {'metadata_semantics_sha256': '07e2bdf657be414f4faa99ea33da9ffd95d9a029f6d179458dcedffc13441ee8',
 'reviewed_training_versions': {'python': '3.13.1',
                                'numpy': '2.5.4',
                                'pandas': '3.1.1',
                                'scikit_learn': '1.9.1',
                                'scipy': '1.18.1',
                                'joblib': '1.6.0'},
 'dataset_sha256': 'e6a9c17ace968ae77f71d7b8ef8ef874bac42b716937fcc7f155464ce98b1445',
 'split_sha256': '2d2d77e37f889135749d80e1638e02fa68dc23ea32beadb6bdc782c6b2d377f3',
 'source_sha256': {'clustering_selection': '26a61dd8d8ea1fb798556db606a3992fa6fc1653ca24942e9aa5f0e5a52dda05',
                   'clustering_candidates': 'd230af5767530659aee3472f685e76398de90d3f85282e6565747ed7de5650a6',
                   'fold_manifest': '4af285e8374ed63d325d66799c5dd90f11468973e14065da06502bc43db95bcb',
                   'anomaly_selection': '61e4a15a48ba768d0697bbe6d6fbf1668f89b48e8e7ab7a417c97e2f9259a75d',
                   'personal_selection': 'c05f3b01d65742c4a0ca40fd610fdd33f6c516ef53a52611bef1b3caf5e31a31'},
 'artifacts': {'clustering': {'filename': 'clustering_pipeline.joblib',
                              'sha256': 'd3364870606254544fa6bcdb3b3a80f65b08e00fefe7e71bc6d5ee1e625acd36'},
               'anomaly': {'filename': 'anomaly_pipeline.joblib',
                           'sha256': 'ffb53e1a447019c092cdcf750925fff374796269bf50dea4b942413bd594ac59'}},
 'evidence': {'clustering_evaluation/evaluation_protocol.json': 'c6c8edbecb5b2347d0e89a60b46f9df31cc1fd4b6f48ea5a0fc2bdd4679e8799',
              'clustering_evaluation/clustering_evaluation_summary.md': 'a45fbfb32eb007cca31808542a07aad79c6b31a7af6516cb1101bc0eaaba7b0a',
              'clustering_evaluation/fold_metrics.csv': 'e1be5325e190303d62311afd2929c7f914b129fd81f7c6460340e99e12aa320d',
              'clustering_evaluation/coverage_sensitivity.csv': '6d9233f05d563faa371a38b343583e92f27a1eb385c52b8bd21eebe795793160',
              'clustering_evaluation/centroid_shifts.csv': '55f4c51bc5736af78c09bdfe74ded3e9625af8a9ad0b69de1925f24830194da0',
              'clustering_evaluation/transition_summary.csv': '10dd74bfda671416707293fecfc6442a28c53a7327dfb869df236a8416ef1e2c',
              'clustering_evaluation/validation_profiles.csv': '1ef7c4e9bf848dc3a41e23575ee1040e95cea45893ff5e353f20822c5de32169',
              'anomaly_evaluation/evaluation_protocol.json': '5e90bbe4a216a865ecf9daaa951f56375be6a01b1f7a3881923ed799b67cb693',
              'anomaly_evaluation/anomaly_evaluation_summary.md': '74633e33558123f8c62a4d8fa461f1750abc5ecaf5e88b2fd88c18999b2b0626',
              'anomaly_evaluation/original_summary.csv': '80f67a5f92cb3877a752f4412aac5b9225cc64c490f17b68fadb76e7a9abfa7f',
              'anomaly_evaluation/scenario_summary.csv': 'd07b59e064fc93e8a721ebaa90adb54bc2e95860de08e65ae95367086baff9a4',
              'anomaly_evaluation/threshold_sensitivity.csv': 'd10c661d61855184114a848ee6a0246ab7fe4c18ae546dd6a97332fdd8cc1b02',
              'anomaly_evaluation/coverage_sensitivity.csv': '700beb7101d46a0720751927a0ba5f9af8b12aad95b71326a6c1fc46dd75b453',
              'personal_baseline_evaluation/evaluation_protocol.json': '221ce81fa4c4e04ecdc3405ca2b68a2301c559d8a931f4fe3ea0c95402d8edcf',
              'personal_baseline_evaluation/personal_evaluation_summary.md': '4303aa2768c447837f8ceaa3b7e38985bedee86738126376d8da57a375f17dec',
              'personal_baseline_evaluation/feature_summary.csv': '73c55f79d88975988a6696e18eb83d91a77ee90ad77e74d05e01ce95173030cf',
              'personal_baseline_evaluation/fold_summary.csv': 'b3486bb2ac33ee9ee21d61b2bf6a72e8c30a312336818dbe798c7a4a2b3f0796',
              'personal_baseline_evaluation/sensitivity_grid.csv': 'ec6425641ce358afc5d3ce38cbd45870638d5b3e84cf993558870abe2c3e6722'}}

SOURCES = {
    'clustering_selection': 'clustering/selection.json',
    'clustering_candidates': 'clustering/candidate_summary.csv',
    'fold_manifest': 'clustering/fold_manifest.json',
    'anomaly_selection': 'anomaly/selection.json',
    'personal_selection': 'personal_baseline/selection.json',
}
CODE_FILES = (
    'config.py', 'preprocessing.py', 'clustering.py', 'anomaly_detection.py',
    'personal_baseline.py', 'train.py', 'inference.py', 'clustering_evaluation.py',
    'anomaly_evaluation.py', 'personal_baseline_evaluation.py',
    'final_evaluation_freeze.py',
)
PROTOCOL = {
    'scope': {'development': {'participants': 25, 'days': 782},
              'held_out': {'participants': 7, 'days': 268}},
    'eligibility': 'Use the original processed dataset unchanged; minimum 480 recorded activity minutes; existing ambiguity and completeness exclusions.',
    'features': ['daily_steps', 'sleep_score', 'stress_score'],
    'clustering': {'feature_set': 'A', 'n_clusters': 4, 'random_state': 42,
                   'n_init': 20, 'max_iter': 300, 'algorithm': 'lloyd'},
    'anomaly': {'feature_set': 'A', 'contamination': 0.05, 'random_state': 42,
                'n_estimators': 200, 'max_samples': 256,
                'threshold': 0.5785098123711094,
                'flag_rule': 'Use existing score_observations; higher score is more unusual; original decision_function < 0 is flagged.'},
    'personal': {'min_history': 14, 'max_history': 30, 'lookback_days': 60,
                 'threshold': 3.5, 'mad_scale': 1.4826,
                 'window': 'Same participant, [date-60 days,date), latest 30 eligible dates.',
                 'decision': 'Any definite flag => flagged; all three assessable and unflagged => unflagged; otherwise insufficient history or indeterminate. Strict abs(robust z) > 3.5.'},
    'evaluation': {
        'population': 'Load trusted unchanged Task 3.5 pipelines in the original compatible runtime. Transform/predict only on held-out rows. Never fit, recalibrate, align on held-out data or select configurations.',
        'clustering': ['occupancy counts and shares including empty clusters', 'participant representation and equal-person shares',
                       'silhouette and negative silhouette share in frozen scaled space (undefined if invalid label count)',
                       'mean squared distance to assigned frozen centroids', 'original-unit feature means by fixed cluster ID',
                       'adjacent calendar-day transitions only; gaps excluded'],
        'anomaly': ['flag count and rate over all 268 eligible days', 'equal-person flag rate',
                    'score distribution', 'per-cluster flag rate and counts'],
        'personal': ['four outcome counts and availability over all eligible days',
                     'flag rate among determinate outcomes', 'equal-person flag rate among participants with decisions',
                     'feature flags and directions', 'zero-MAD cases and history audit'],
        'comparison': ['paired population/personal 2x2 counts only on determinate personal days',
                       'agreement and Jaccard with explicit denominators (undefined if denominator zero)',
                       'population flag rate on personal unavailable days separately'],
        'interpretation': 'Descriptive only; no verified anomaly labels, no accuracy/precision/recall/false-positive or clinical claims. Do not select thresholds after viewing held-out results.',
        'exports': 'Aggregate tables and plots, protocol fingerprint, verification summary; participant-day data stays local. Record any failure, no silent fallback.',
        'authorization': 'Separate subsequent task; freeze itself never scores held-out rows.',
    },
}

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def canonical_sha(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'),
                                     allow_nan=False).encode()).hexdigest()

def text_sha(path):
    # Normalize UTF-8 BOM and CRLF only, not numeric values or JSON fields.
    return hashlib.sha256(Path(path).read_text(encoding='utf-8-sig').encode()).hexdigest()

def require_hash(path, expected, *, text=False):
    actual = text_sha(path) if text else sha(path)
    if actual != expected:
        raise ValueError(f'Checkpoint mismatch: {path}')
    return actual

def runtime_versions():
    return {'python': platform.python_version(),
            **{name.replace('-', '_'): version(name)
               for name in ('numpy', 'pandas', 'scikit-learn', 'scipy', 'joblib')}}

def build_freeze(dataset_path, split_path, reports_dir, models_dir, src_dir):
    """Read-only preflight. Returns deterministic JSON, even if runtime gate fails."""
    reports, models, src = map(Path, (reports_dir, models_dir, src_dir))
    dataset_hash = require_hash(dataset_path, REVIEWED['dataset_sha256'])
    split_hash = require_hash(split_path, REVIEWED['split_sha256'])
    selection_hashes = {k: require_hash(reports / rel, REVIEWED['source_sha256'][k])
                        for k, rel in SOURCES.items()}
    evidence_hashes = {rel: require_hash(reports / rel, wanted, text=True)
                       for rel, wanted in REVIEWED['evidence'].items()}
    md = models / 'model_metadata.json'
    metadata = json.loads(md.read_text(encoding='utf-8-sig'))
    if canonical_sha({k: v for k, v in metadata.items() if k != 'versions'}) != REVIEWED['metadata_semantics_sha256']:
        raise ValueError('Reviewed model metadata differs (excluding runtime version fields).')
    artifact_hashes = {kind: require_hash(models / spec['filename'], spec['sha256'])
                       for kind, spec in REVIEWED['artifacts'].items()}
    code_hashes = {f: sha(src / f) for f in CODE_FILES}
    current = runtime_versions()
    reviewed_versions = REVIEWED['reviewed_training_versions']
    runtime_gate = (current == metadata['versions'] == reviewed_versions)
    result = {
        'schema_version': 1, 'task': '4.4', 'state': 'configuration_frozen',
        'held_out_scored': False, 'model_fitted': False, 'protocol': PROTOCOL,
        'fingerprints': {'dataset': dataset_hash, 'split': split_hash,
                         'selection_sources': selection_hashes,
                         'reviewed_evidence_text': evidence_hashes,
                         'model_metadata': sha(md), 'model_artifacts': artifact_hashes,
                         'source_code': code_hashes},
        'runtime': {'reviewed_training': reviewed_versions, 'local_metadata': metadata['versions'],
                    'current': current, 'gate_passed': runtime_gate,
                    'action': 'Use and verify original training environment before scoring; do not edit metadata or retrain to bypass this gate.'},
        'held_out_authorized': False,
    }
    # Detach nested constants from the caller to prevent accidental mutation.
    return json.loads(json.dumps(result, allow_nan=False))

def write_freeze(path, payload):
    """Create once; a byte-identical repeat is a no-op. Never overwrite a freeze."""
    path = Path(path)
    content = (json.dumps(payload, sort_keys=True, indent=2, allow_nan=False)+'\n').encode()
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        if path.read_bytes() != content:
            raise ValueError('Freeze already exists and differs. Stop; document and review changes.')
        return False
    # Publish only a fully written file, without replacing an existing target.
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        tmp.write(content)
        tmp.flush()
        os.fsync(tmp.fileno())
        temp = Path(tmp.name)
    try:
        os.link(temp, path)
    finally:
        temp.unlink()
    return True

def verify_freeze(path, dataset_path, split_path, reports_dir, models_dir, src_dir):
    """Rebuild the checkpoint to detect edits; fail closed if runtime not compatible.

    This is a prerequisite check, not authorization or scoring.
    """
    frozen = json.loads(Path(path).read_text(encoding='utf-8'))
    fresh = build_freeze(dataset_path, split_path, reports_dir, models_dir, src_dir)
    # Runtime can legitimately change when returning to the original environment.
    # Metadata hash and all non-runtime state must remain exactly pinned.
    if {k:v for k,v in frozen.items() if k != 'runtime'} != {k:v for k,v in fresh.items() if k != 'runtime'}:
        raise ValueError('Frozen checkpoint changed.')
    if not fresh['runtime']['gate_passed']:
        raise ValueError('Original training environment required; no scoring allowed.')
    return fresh

def main():
    from src.config import PROCESSED_DATA_FILE, PARTICIPANT_SPLIT_FILE, REPORTS_DIR, MODELS_DIR
    src = Path(__file__).resolve().parent
    target = Path(REPORTS_DIR) / 'final_evaluation' / 'evaluation_freeze.json'
    payload = build_freeze(PROCESSED_DATA_FILE, PARTICIPANT_SPLIT_FILE, REPORTS_DIR, MODELS_DIR, src)
    created = write_freeze(target, payload)
    print('Freeze created' if created else 'Existing identical freeze verified')
    print('Runtime gate:', 'PASS' if payload['runtime']['gate_passed'] else 'BLOCKED — review original training environment')
    print('Held-out observations scored: 0')
    print('Freeze SHA-256:', sha(target))
    print(target)

if __name__ == '__main__':
    main()
