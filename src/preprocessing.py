"""Leakage-safe feature preparation for SomaMind population models."""
from dataclasses import dataclass
from pathlib import Path
import hashlib
import json
from typing import Iterator

import numpy as np
import pandas as pd
from sklearn.model_selection import GroupKFold
from sklearn.preprocessing import StandardScaler

from src.config import (
    PROCESSED_DATA_FILE, PARTICIPANT_SPLIT_FILE, CV_N_SPLITS,
    BASIC_FEATURES, EXTENDED_FEATURES, BEHAVIOR_FEATURES, KEY_COLUMNS,
)
from src.data_validation import validate_final_dataset


@dataclass(frozen=True)
class ParticipantSplit:
    development_ids: tuple[str, ...]
    held_out_ids: tuple[str, ...]
    dataset_sha256: str
    random_state: int
    requested_test_fraction: float


@dataclass(frozen=True)
class FeatureData:
    X: pd.DataFrame
    metadata: pd.DataFrame

    @property
    def groups(self) -> pd.Series:
        return self.metadata['participant_id']


def load_processed_dataset(path: Path = PROCESSED_DATA_FILE) -> pd.DataFrame:
    df = pd.read_csv(path, dtype={'participant_id': 'string'}, parse_dates=['date'])
    validate_final_dataset(df)
    return df.sort_values(KEY_COLUMNS).reset_index(drop=True)


def _dataset_ids(df: pd.DataFrame) -> set[str]:
    ids = df['participant_id']
    if ids.isna().any() or not all(isinstance(x, str) and x.strip() for x in ids.unique()):
        raise ValueError('Participant IDs must be nonempty strings.')
    return set(ids.unique())


def _validate_membership(df: pd.DataFrame, split: ParticipantSplit) -> None:
    dev, test = set(split.development_ids), set(split.held_out_ids)
    if not dev or not test:
        raise ValueError('Both participant partitions must be nonempty.')
    if len(dev) != len(split.development_ids) or len(test) != len(split.held_out_ids):
        raise ValueError('Duplicate IDs in participant split.')
    if dev & test:
        raise ValueError('Participant leakage: development and held-out IDs overlap.')
    if dev | test != _dataset_ids(df):
        raise ValueError('Split IDs do not exactly match the dataset participants.')


def load_participant_split(df: pd.DataFrame,
                           dataset_path: Path = PROCESSED_DATA_FILE,
                           split_path: Path = PARTICIPANT_SPLIT_FILE) -> ParticipantSplit:
    """Verify the existing EDA split. Never generate or repair it silently."""
    dataset_path, split_path = Path(dataset_path), Path(split_path)
    if not split_path.is_file():
        raise FileNotFoundError(f'Existing EDA split not found: {split_path}')
    payload = json.loads(split_path.read_text(encoding='utf-8'))
    required = {'development_ids', 'held_out_ids', 'dataset_sha256',
                'random_state', 'requested_test_fraction'}
    if not isinstance(payload, dict) or not required.issubset(payload):
        raise ValueError('Invalid participant split schema.')
    for key in ('development_ids', 'held_out_ids'):
        values = payload[key]
        if not isinstance(values, list) or not all(isinstance(v, str) and v.strip() for v in values):
            raise ValueError(f'{key}: expected a list of nonempty string IDs.')
    seed = payload['random_state']
    fraction = payload['requested_test_fraction']
    if type(seed) is not int or type(fraction) not in (int, float) or not 0 < fraction < 1:
        raise ValueError('Invalid split metadata.')
    digest = hashlib.sha256(dataset_path.read_bytes()).hexdigest()
    if payload['dataset_sha256'] != digest:
        raise ValueError('Processed dataset SHA-256 mismatch; review the saved split.')
    split = ParticipantSplit(tuple(payload['development_ids']), tuple(payload['held_out_ids']),
                             digest, seed, float(fraction))
    _validate_membership(df, split)
    return split


def split_dataset(df: pd.DataFrame, split: ParticipantSplit) -> tuple[pd.DataFrame, pd.DataFrame]:
    _validate_membership(df, split)
    dev = df.loc[df['participant_id'].isin(split.development_ids)].copy()
    held = df.loc[df['participant_id'].isin(split.held_out_ids)].copy()
    return (dev.sort_values(KEY_COLUMNS).reset_index(drop=True),
            held.sort_values(KEY_COLUMNS).reset_index(drop=True))


def get_feature_columns(feature_set: str = 'A') -> list[str]:
    choices = {'A': BASIC_FEATURES, 'B': EXTENDED_FEATURES, 'C': BEHAVIOR_FEATURES}
    if feature_set not in choices:
        raise ValueError(f'Unknown feature set: {feature_set!r}. Choose A, B or C.')
    return list(choices[feature_set])


def prepare_feature_data(df: pd.DataFrame, feature_set: str = 'A') -> FeatureData:
    columns = get_feature_columns(feature_set)
    missing = set(columns + KEY_COLUMNS) - set(df.columns)
    if missing:
        raise ValueError(f'Missing feature or metadata columns: {sorted(missing)}')
    if df.empty or not df.columns.is_unique or df[KEY_COLUMNS].isna().any().any():
        raise ValueError('Invalid feature input: empty data, repeated columns or missing metadata.')
    if df.duplicated(KEY_COLUMNS).any():
        raise ValueError('Duplicate participant-day records.')
    _dataset_ids(df)
    if not pd.api.types.is_datetime64_any_dtype(df['date']) or df['date'].dt.tz is not None or not df['date'].eq(df['date'].dt.normalize()).all():
        raise ValueError('Dates must be timezone-naive calendar dates.')
    X = df[columns].copy().reset_index(drop=True)
    for column in columns:
        if not pd.api.types.is_numeric_dtype(X[column]) or pd.api.types.is_bool_dtype(X[column]) or pd.api.types.is_complex_dtype(X[column]):
            raise ValueError(f'{column}: expected real numeric features.')
    if X.isna().any().any() or not np.isfinite(X.to_numpy(dtype=float)).all():
        raise ValueError('Feature matrix contains missing or non-finite values.')
    metadata = df[KEY_COLUMNS].copy().reset_index(drop=True)
    return FeatureData(X=X, metadata=metadata)


def iter_development_folds(data: FeatureData, split: ParticipantSplit,
                           n_splits: int = CV_N_SPLITS) -> Iterator[tuple[np.ndarray, np.ndarray]]:
    """Yield positional train/validation indices, on development participants only."""
    if len(data.X) != len(data.metadata) or not data.X.index.equals(data.metadata.index):
        raise ValueError('Feature rows and metadata are not aligned.')
    groups = data.groups
    if _dataset_ids(data.metadata) != set(split.development_ids) or set(groups) & set(split.held_out_ids):
        raise ValueError('Cross-validation requires exactly the development participants.')
    if type(n_splits) is not int or not 2 <= n_splits <= groups.nunique():
        raise ValueError('Invalid number of group folds.')
    splitter = GroupKFold(n_splits=n_splits)
    for train_idx, val_idx in splitter.split(data.X, groups=groups):
        if set(groups.iloc[train_idx]) & set(groups.iloc[val_idx]):
            raise RuntimeError('Participant leakage inside cross-validation.')
        yield train_idx, val_idx


def make_scaler() -> StandardScaler:
    """Return a fresh unfitted transformer for use inside an sklearn Pipeline."""
    return StandardScaler()
