"""Chronological personal deviations, in original measurement units (not diagnosis)."""
from dataclasses import dataclass
import numpy as np
import pandas as pd
from src.config import BASIC_FEATURES, KEY_COLUMNS, MIN_PERSONAL_HISTORY_DAYS

MAD_SCALE = 1.4826
HISTORY_REQUIREMENTS = (7, 14, 30)
LOOKBACK_DAYS = (30, 60, 90)

@dataclass(frozen=True)
class BaselineConfig:
    min_history: int = MIN_PERSONAL_HISTORY_DAYS
    max_history: int = 30
    lookback_days: int = 60
    threshold: float = 3.5

    def __post_init__(self):
        if any(type(x) is not int or x < 1 for x in (self.min_history, self.max_history, self.lookback_days)):
            raise ValueError('History and lookback must be positive integers.')
        if self.min_history > self.max_history:
            raise ValueError('Minimum history exceeds maximum history.')
        if isinstance(self.threshold, (bool, np.bool_)) or not isinstance(self.threshold, (int, float, np.integer, np.floating)) or not np.isfinite(self.threshold) or self.threshold <= 0:
            raise ValueError('Threshold must be finite and positive.')


def _validate_rows(df, features):
    if not features or len(set(features)) != len(features) or not set(features) <= set(BASIC_FEATURES):
        raise ValueError('Select unique Model A features only.')
    if not df.columns.is_unique or not set(KEY_COLUMNS + list(features)) <= set(df.columns):
        raise ValueError('Missing or duplicate input columns.')
    if df[KEY_COLUMNS].isna().any().any() or df.duplicated(KEY_COLUMNS).any():
        raise ValueError('Missing or duplicate participant-day keys.')
    if not all(isinstance(x, str) and x.strip() for x in df['participant_id']):
        raise ValueError('Participant IDs must be nonempty strings.')
    date = df['date']
    if not pd.api.types.is_datetime64_any_dtype(date) or date.dt.tz is not None or not date.eq(date.dt.normalize()).all():
        raise ValueError('Dates must be timezone-naive calendar dates.')
    for feature in features:
        x = df[feature]
        if not pd.api.types.is_numeric_dtype(x) or pd.api.types.is_bool_dtype(x) or pd.api.types.is_complex_dtype(x) or x.isna().any() or not np.isfinite(x.to_numpy(dtype=float)).all():
            raise ValueError(f'{feature}: expected finite real measurements.')
        if (x < 0).any() or (feature == 'daily_steps' and (x % 1 != 0).any()) or (feature != 'daily_steps' and (x > 100).any()):
            raise ValueError(f'{feature}: invalid measurement range.')


def _history_window(rows, participant_id, date, config):
    return rows.loc[(rows.participant_id == participant_id) & (rows.date < date) &
                    (rows.date >= date - pd.Timedelta(days=config.lookback_days))].sort_values('date').tail(config.max_history)


def select_history(rows, participant_id, date, config=BaselineConfig(), features=tuple(BASIC_FEATURES)):
    """Select at most max_history eligible days within [date-lookback, date)."""
    _validate_rows(rows, features)
    date = pd.Timestamp(date)
    if pd.isna(date) or date.tz is not None or date != date.normalize() or not isinstance(participant_id,str) or not participant_id.strip():
        raise ValueError('Expected a participant ID and a calendar date.')
    return _history_window(rows, participant_id, date, config).copy()


def robust_deviation(value, history, threshold=3.5):
    """Return median, raw MAD, signed score, nullable flag, status and direction."""
    config = BaselineConfig(threshold=threshold)
    h = np.asarray(history, dtype=float)
    if h.ndim != 1 or not h.size or not np.isfinite(h).all() or not np.isfinite(value):
        raise ValueError('Expected nonempty finite historical and current values.')
    med = float(np.median(h))
    mad = float(np.median(np.abs(h-med)))
    diff = float(value-med)
    direction = 'above' if diff > 0 else 'below' if diff < 0 else 'equal'
    if mad == 0:
        if diff == 0:
            return med, mad, 0.0, False, 'zero_mad_match', direction
        return med, mad, np.nan, pd.NA, 'zero_mad_change', direction
    z = diff/(MAD_SCALE*mad)
    return med, mad, z, bool(abs(z)>config.threshold), 'scored', direction


def _score_day(current, history, config, features):
    n = len(history)
    first = history.date.min() if n else pd.NaT
    last = history.date.max() if n else pd.NaT
    records = []
    for feature in features:
        value = float(current[feature])
        if n < config.min_history:
            med, mad, z, flag, status, direction = np.nan, np.nan, np.nan, pd.NA, 'insufficient_history', 'unknown'
        else:
            med, mad, z, flag, status, direction = robust_deviation(value, history[feature], config.threshold)
        records.append(dict(participant_id=current['participant_id'], date=current['date'], feature=feature,
                            value=value, history_count=n, history_first_date=first, history_last_date=last,
                            days_since_last=(current['date']-last).days if n else np.nan,
                            median=med, mad=mad, difference=value-med, robust_z=z,
                            direction=direction, status=status, is_personal_deviation=flag))
    return records


def _frame(records):
    result = pd.DataFrame(records)
    result['is_personal_deviation'] = result['is_personal_deviation'].astype('boolean')
    result['days_since_last'] = result['days_since_last'].astype('Int64')
    return result


def score_personal_day(current, history, config=BaselineConfig(), features=tuple(BASIC_FEATURES)):
    """Score a single current row; other participants, same day and future excluded."""
    current_df = pd.DataFrame([dict(current)])
    _validate_rows(current_df, features)
    h = select_history(history, current['participant_id'], current['date'], config, features)
    return _frame(_score_day(current_df.iloc[0], h, config, features))


def score_personal_history(rows, config=BaselineConfig(), features=tuple(BASIC_FEATURES)):
    """Walk forward independently for each participant. No fitted population parameters."""
    _validate_rows(rows, features)
    if rows.empty:
        raise ValueError('No observations to score.')
    records = []
    for _, group in rows.sort_values(KEY_COLUMNS).groupby('participant_id', sort=False):
        for i in range(len(group)):
            current = group.iloc[i]
            prior = group.iloc[max(0,i-config.max_history):i]
            prior = prior.loc[prior.date >= current.date-pd.Timedelta(days=config.lookback_days)]
            records.extend(_score_day(current, prior, config, features))
    return _frame(records)


def summarize_personal_days(scores):
    """True if any feature flagged; False only if all assessable and unflagged; else NA."""
    records = []
    for (pid,date), g in scores.groupby(KEY_COLUMNS, sort=False):
        flags = g.is_personal_deviation
        flagged = int(flags.fillna(False).sum())
        assessed = int(flags.notna().sum())
        status = ('flagged' if flagged else 'not_flagged' if assessed == len(g) else
                  'insufficient_history' if (g.status == 'insufficient_history').all() else 'indeterminate')
        records.append(dict(participant_id=pid,date=date,history_count=int(g.history_count.iloc[0]),
                            days_since_last=g.days_since_last.iloc[0], assessed_features=assessed,
                            flagged_features=flagged, total_features=len(g), status=status,
                            personal_flag=True if flagged else False if assessed==len(g) else pd.NA))
    df = pd.DataFrame(records)
    df['personal_flag'] = df.personal_flag.astype('boolean')
    return df


def compare_history_settings(rows, configs):
    records = []
    for c in configs:
        scores = score_personal_history(rows,c)
        days = summarize_personal_days(scores)
        ready = days.history_count >= c.min_history
        decided = days.personal_flag.notna()
        flags = days.personal_flag.fillna(False)
        records.append(dict(min_history=c.min_history,max_history=c.max_history,lookback_days=c.lookback_days,
                            threshold=c.threshold,total_days=len(days),history_ready_days=int(ready.sum()),
                            history_ready_participants=days.loc[ready,'participant_id'].nunique(),
                            fully_assessed_days=int((days.assessed_features==days.total_features).sum()),
                            decided_days=int(decided.sum()),flagged_days=int(flags.sum()),
                            flag_rate_decided=float(flags.sum()/decided.sum()) if decided.any() else np.nan,
                            indeterminate_ready_days=int((ready & ~decided).sum())))
    return pd.DataFrame(records)
