"""Adapter to the existing, frozen SomaMind inference API.

No fitting, persistence, or held-out prediction. Production loads only trusted
original artifacts after the approved runtime migration gate; test injection
does not bypass the production path.
"""
from collections.abc import Callable
from datetime import timedelta
import hashlib
import importlib
import json
import logging
import math
from pathlib import Path
from threading import RLock
from typing import Protocol

from ..schemas import (
    AnalysisRequest, AnalysisResponse, DailyMeasurement, ModelReadiness,
    PersonalFeatureResult, PersonalResult, PopulationResult,
)
from .overview import sample_history, LocalReader
from .patterns import FREEZE_SHA256, METADATA_SHA256, load_patterns

LOG = logging.getLogger(__name__)
ROOT = Path(__file__).resolve().parents[3]
RECEIPT_SHA256 = '23c991f492742ee1591c95ccf1ac5555e079553355eaaf4c121eaf19ecee4500'
COMPATIBILITY_SHA256 = '71264ce73799658280120febd1c41989a51b389447f1ba4657040393c39531d0'
FEATURES = ('daily_steps','sleep_score','stress_score')
THRESHOLD = 0.5785098123711094
# Local synthetic identities never reuse research participant IDs.
IDENTITY = {'local':'somamind-local-user', 'sample':'somamind-fictional-sample'}


class AnalysisUnavailable(RuntimeError):
    pass


def require_digest(path: Path, expected: str) -> None:
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(f'Checkpoint fingerprint mismatch: {path.name}')


def verify_receipt(saved: dict, actual: dict) -> None:
    """Same tolerance as Task 4.5, without importing/running held-out evaluation."""
    numeric = {'silhouette','inertia_per_row'}
    if saved.keys() != actual.keys() or any(saved[k] != actual[k] for k in actual if k not in numeric):
        raise ValueError('Compatibility receipt differs from reproduced checks')
    for k in numeric:
        if not math.isclose(saved[k], actual[k], rel_tol=1e-8, abs_tol=1e-10):
            raise ValueError('Compatibility metric mismatch')
    if actual['checks_passed'] is not True or actual['held_out_scored'] is not False or actual['model_fitted'] is not False:
        raise ValueError('Invalid compatibility state')


def load_verified_inference():
    """Use exactly the existing Task 4.4 migration path; never modify its files.

    This checks the original freeze, original local metadata/artifact/source
    fingerprints and approved runtime; check_development reproduces ONLY
    development reference aggregates and loads the original trusted artifacts.
    No held-out predictions are made, and no new receipt is written.
    """
    src_dir = ROOT / 'src'
    # Check compatibility code before importing it (the original file is not
    # a freeze input but is pinned by the reviewed compatibility receipt).
    require_digest(src_dir/'runtime_compatibility.py', COMPATIBILITY_SHA256)
    require_digest(src_dir/'config.py', '38b85ba7435be59fa3ab43659d8af4af8872af9c6477682051982e0cbc0afc02')
    config = importlib.import_module('src.config')
    if Path(config.__file__).resolve().parent != src_dir.resolve():
        raise ValueError('Unexpected ML source directory')
    reports, models = Path(config.REPORTS_DIR), Path(config.MODELS_DIR)
    folder = reports/'final_evaluation'
    freeze_path, receipt_path = folder/'evaluation_freeze.json', folder/'runtime_compatibility.json'
    require_digest(freeze_path, FREEZE_SHA256)
    require_digest(receipt_path, RECEIPT_SHA256)
    require_digest(models/'model_metadata.json', METADATA_SHA256)
    frozen = json.loads(freeze_path.read_bytes())
    # Check every original source file BEFORE importing the compatibility module
    # or inference implementation. The existing migration gate checks again.
    for filename, digest in frozen['fingerprints']['source_code'].items():
        require_digest(src_dir/filename, digest)
    compatibility = importlib.import_module('src.runtime_compatibility')
    if Path(compatibility.__file__).resolve() != (src_dir/'runtime_compatibility.py').resolve():
        raise ValueError('Unexpected compatibility module')
    artifacts, reproduced = compatibility.check_development(
        freeze_path, config.PROCESSED_DATA_FILE, config.PARTICIPANT_SPLIT_FILE,
        reports, models, src_dir,
    )
    verify_receipt(json.loads(receipt_path.read_bytes()), reproduced)
    inference = importlib.import_module('src.inference')
    if Path(inference.__file__).resolve() != (src_dir/'inference.py').resolve():
        raise ValueError('Unexpected inference module')
    return inference, artifacts


def prior_history(request: AnalysisRequest, reader: LocalReader | None) -> list[DailyMeasurement]:
    rows = sample_history() if request.history_source == 'sample' else (reader() if reader else None)
    if rows is None:
        raise AnalysisUnavailable('Local history is not connected.')
    end = request.observation.date
    start = end - timedelta(days=60)
    # Guard before passing to the original chronological scorer; it also
    # independently applies the same window and maximum.
    prior = sorted((r for r in rows if start <= r.date < end),key=lambda r:r.date)
    if len({r.date for r in prior}) != len(prior):
        raise AnalysisUnavailable('Local history contains duplicate dates.')
    return prior[-30:]


def _nullable(value, pd):
    return None if pd.isna(value) else float(value)


def adapt_result(request: AnalysisRequest, raw: dict, expected_history: int, pd) -> AnalysisResponse:
    """Convert original native results, nullable pandas columns -> JSON null."""
    profiles = load_patterns().profiles
    cluster = int(raw['cluster'])
    if cluster not in range(4) or raw['cluster_label'] != profiles[cluster].label:
        raise ValueError('Unexpected cluster identity')
    score, decision, threshold = (float(raw[k]) for k in ('population_anomaly_score','population_decision_function','population_threshold'))
    flag = bool(raw['population_flag'])
    if (not all(math.isfinite(x) for x in (score,decision,threshold))
        or not math.isclose(threshold,THRESHOLD,rel_tol=0,abs_tol=1e-12)
        or not math.isclose(score+decision,threshold,rel_tol=0,abs_tol=1e-12)
        or flag != (decision < 0)):
        raise ValueError('Unexpected population score contract')
    if int(raw['history_count']) != expected_history:
        raise ValueError('Chronological history count differs')
    feature_rows = raw['personal_features'].to_dict(orient='records')
    if [r['feature'] for r in feature_rows] != list(FEATURES):
        raise ValueError('Unexpected personal feature order')
    features = [
        PersonalFeatureResult(feature=r['feature'],value=float(r['value']),
                              median=_nullable(r['median'],pd),mad=_nullable(r['mad'],pd),
                              difference=_nullable(r['difference'],pd),robust_z=_nullable(r['robust_z'],pd),
                              direction=r['direction'],status=r['status'],
                              flagged=None if pd.isna(r['is_personal_deviation']) else bool(r['is_personal_deviation']))
        for r in feature_rows
    ]
    flags = [f.flagged for f in features]
    expected_status = ('insufficient_history' if expected_history < 14 else
                       'flagged' if any(f is True for f in flags) else
                       'not_flagged' if all(f is False for f in flags) else 'indeterminate')
    expected_flag = True if expected_status=='flagged' else False if expected_status=='not_flagged' else None
    pf = None if pd.isna(raw['personal_flag']) else bool(raw['personal_flag'])
    if raw['personal_status'] != expected_status or pf is not expected_flag:
        raise ValueError('Unexpected personal status contract')
    return AnalysisResponse(history_source=request.history_source,observation=request.observation,
        population=PopulationResult(cluster=cluster,cluster_label=raw['cluster_label'],anomaly_score=score,
                                    decision_function=decision,threshold=threshold,flagged=flag),
        personal=PersonalResult(status=expected_status,flagged=pf,history_count=expected_history,features=features))


class Analyzer(Protocol):
    def readiness(self) -> ModelReadiness: ...
    def analyze(self, request: AnalysisRequest, reader: LocalReader | None) -> AnalysisResponse: ...


class FrozenAnalyzer:
    def __init__(self, loader: Callable = load_verified_inference):
        self._loader = loader
        self._loaded = None
        self._status = 'not_checked'
        self._lock = RLock()

    def readiness(self) -> ModelReadiness:
        messages = {
            'not_checked':'Original model checks run on the first analysis.',
            'ready':'Frozen models verified in the approved runtime.',
            'unavailable':'Original model verification or inference failed. Check the backend instructions and restart after resolving.',
        }
        return ModelReadiness(status=self._status, message=messages[self._status])

    def analyze(self, request: AnalysisRequest, reader: LocalReader | None) -> AnalysisResponse:
        history = prior_history(request, reader)
        with self._lock:
            try:
                if self._loaded is None:
                    self._loaded = self._loader()
                inference, artifacts = self._loaded
                import pandas as pd
                pid = IDENTITY[request.history_source]
                def row(entry):
                    return {'participant_id':pid,'date':pd.Timestamp(entry.date),
                            **{key:getattr(entry,key) for key in FEATURES}}
                frame = pd.DataFrame([row(x) for x in history]) if history else inference.empty_history()
                current = row(request.observation)
                raw = inference.analyze_observation(current, frame, artifacts)
                result = adapt_result(request, raw, len(history), pd)
                self._status = 'ready'
                return result
            except Exception:
                # Avoid logging measurement values, paths or model internals.
                LOG.warning('Frozen model verification or inference failed; check the read-only verification command.')
                self._loaded = None
                self._status = 'unavailable'
                raise AnalysisUnavailable('Frozen model analysis unavailable.') from None
