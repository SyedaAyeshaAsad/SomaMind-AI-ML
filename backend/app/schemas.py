"""API schemas for the application foundation."""
from typing import Literal
from pydantic import BaseModel


class HealthResponse(BaseModel):
    status: Literal['ok'] = 'ok'
    service: Literal['somamind-project2'] = 'somamind-project2'
    api_version: Literal['1'] = '1'
    model_status: Literal['not_checked'] = 'not_checked'


# Shared daily measurements (no participant IDs in browser responses).
from datetime import date
from pydantic import Field, ConfigDict


class DailyMeasurement(BaseModel):
    model_config = ConfigDict(extra='forbid', frozen=True)
    date: date
    daily_steps: int = Field(strict=True, ge=0)
    sleep_score: float = Field(ge=0, le=100, allow_inf_nan=False)
    stress_score: float = Field(ge=0, le=100, allow_inf_nan=False)


class PeriodSummary(BaseModel):
    start: date
    end: date
    recorded_days: int
    calendar_days: int
    daily_steps: float | None = None
    sleep_score: float | None = None
    stress_score: float | None = None


class OverviewResponse(BaseModel):
    source: Literal['sample', 'local']
    status: Literal['ready', 'empty', 'not_connected']
    range: Literal['7', '14', '30', 'all']
    latest_date: date | None = None
    current: PeriodSummary | None = None
    previous: PeriodSummary | None = None
    observations: list[DailyMeasurement] = Field(default_factory=list)


class ClusterProfile(BaseModel):
    model_config = ConfigDict(extra='forbid', frozen=True)
    cluster: int = Field(strict=True, ge=0, le=3)
    label: str = Field(min_length=1, max_length=120)
    observations: int = Field(strict=True, gt=0)
    share: float = Field(gt=0, le=1, allow_inf_nan=False)
    participants: int = Field(strict=True, gt=0)
    daily_steps: float = Field(ge=0, allow_inf_nan=False)
    sleep_score: float = Field(ge=0, le=100, allow_inf_nan=False)
    stress_score: float = Field(ge=0, le=100, allow_inf_nan=False)


class PatternResponse(BaseModel):
    model_config = ConfigDict(extra='forbid', frozen=True)
    source: Literal['development_only']
    algorithm: Literal['K-Means']
    feature_set: Literal['A']
    feature_columns: tuple[Literal['daily_steps'], Literal['sleep_score'], Literal['stress_score']]
    observations: Literal[782]
    participants: Literal[25]
    n_clusters: Literal[4]
    metadata_sha256: str = Field(pattern=r'^[0-9a-f]{64}$')
    profiles: tuple[ClusterProfile, ...] = Field(min_length=4, max_length=4)


# Daily Log uses a bounded calendar day and numeric JSON values.
# These limits are input/technical constraints, not health thresholds.
from pydantic import field_validator

MIN_LOG_DATE = date(1900, 1, 1)
MAX_LOG_STEPS = 1_000_000


class DailyLogEntry(DailyMeasurement):
    daily_steps: int = Field(strict=True, ge=0, le=MAX_LOG_STEPS)
    sleep_score: float = Field(strict=True, ge=0, le=100, allow_inf_nan=False)
    stress_score: float = Field(strict=True, ge=0, le=100, allow_inf_nan=False)

    @field_validator('date', mode='before')
    @classmethod
    def calendar_date(cls, value):
        if type(value) is date:
            return value
        if not isinstance(value, str) or len(value) != 10:
            raise ValueError('Use a calendar date in YYYY-MM-DD format')
        try:
            actual = date.fromisoformat(value)
        except ValueError:
            raise ValueError('Use a valid calendar date') from None
        if actual.isoformat() != value:
            raise ValueError('Use a calendar date in YYYY-MM-DD format')
        return actual

    @field_validator('date')
    @classmethod
    def past_or_today(cls, value):
        if not MIN_LOG_DATE <= value <= date.today():
            raise ValueError('Date must be between 1900-01-01 and today')
        return value


class DailyLogResponse(BaseModel):
    source: Literal['local'] = 'local'
    observations: list[DailyLogEntry]


class AnalysisRequest(BaseModel):
    model_config = ConfigDict(extra='forbid')
    history_source: Literal['sample', 'local']
    observation: DailyLogEntry


class PopulationResult(BaseModel):
    cluster: int = Field(ge=0, le=3)
    cluster_label: str
    anomaly_score: float = Field(allow_inf_nan=False)
    decision_function: float = Field(allow_inf_nan=False)
    threshold: float = Field(allow_inf_nan=False)
    flagged: bool


class PersonalFeatureResult(BaseModel):
    feature: Literal['daily_steps','sleep_score','stress_score']
    value: float = Field(allow_inf_nan=False)
    median: float | None = Field(default=None, allow_inf_nan=False)
    mad: float | None = Field(default=None, allow_inf_nan=False)
    difference: float | None = Field(default=None, allow_inf_nan=False)
    robust_z: float | None = Field(default=None, allow_inf_nan=False)
    direction: Literal['above','below','equal','unknown']
    status: Literal['scored','zero_mad_match','zero_mad_change','insufficient_history']
    flagged: bool | None


class PersonalResult(BaseModel):
    status: Literal['flagged','not_flagged','indeterminate','insufficient_history']
    flagged: bool | None
    history_count: int = Field(ge=0, le=30)
    min_history: Literal[14] = 14
    max_history: Literal[30] = 30
    lookback_days: Literal[60] = 60
    threshold: Literal[3.5] = 3.5
    features: list[PersonalFeatureResult] = Field(min_length=3, max_length=3)


class AnalysisResponse(BaseModel):
    history_source: Literal['sample','local']
    observation: DailyLogEntry
    population: PopulationResult
    personal: PersonalResult


class ModelReadiness(BaseModel):
    status: Literal['not_checked','ready','unavailable']
    message: str
