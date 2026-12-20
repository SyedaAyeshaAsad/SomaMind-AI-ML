"""Read-only history projection. No ML or dataset imports.

The local reader is deliberately injectable; Task 5.4 will connect SQLite.
None indicates an unconnected source, [] a connected but empty source.
"""
from collections.abc import Callable, Sequence
from datetime import date, timedelta
from statistics import mean
from typing import Literal
from ..schemas import DailyMeasurement, OverviewResponse, PeriodSummary

Source = Literal['sample', 'local']
Range = Literal['7', '14', '30', 'all']
LocalReader = Callable[[], Sequence[DailyMeasurement] | None]
FEATURES = ('daily_steps', 'sleep_score', 'stress_score')


def sample_history() -> list[DailyMeasurement]:
    """Fixed fictional series; intentionally missing three calendar dates."""
    start = date(2026, 5, 20)
    rows = []
    for i in range(42):
        if i in (9, 23, 36):
            continue
        rows.append(DailyMeasurement(
            date=start + timedelta(days=i),
            daily_steps=4200 + ((i * 1739 + i * i * 31) % 7600),
            sleep_score=63 + ((i * 11 + i * i) % 29),
            stress_score=19 + ((i * 13 + i * i * 3) % 52),
        ))
    return rows


def summarize(rows: Sequence[DailyMeasurement], start: date, end: date) -> PeriodSummary:
    selected = [r for r in rows if start <= r.date <= end]
    return PeriodSummary(start=start, end=end, calendar_days=(end - start).days + 1,
                         recorded_days=len(selected), **{
        key: mean(getattr(r, key) for r in selected) if selected else None for key in FEATURES
    })


def build_overview(source: Source, selected_range: Range,
                   local_reader: LocalReader | None = None) -> OverviewResponse:
    rows = sample_history() if source == 'sample' else (local_reader() if local_reader else None)
    if rows is None:
        return OverviewResponse(source=source, status='not_connected', range=selected_range)
    ordered = sorted(rows, key=lambda row: row.date)
    if not ordered:
        return OverviewResponse(source=source, status='empty', range=selected_range)
    if len({r.date for r in ordered}) != len(ordered):
        raise ValueError('History contains duplicate calendar dates')
    latest = ordered[-1].date
    if selected_range == 'all':
        start = ordered[0].date
        previous = None
    else:
        length = int(selected_range)
        start = latest - timedelta(days=length - 1)
        previous = summarize(ordered, start - timedelta(days=length), start - timedelta(days=1))
    return OverviewResponse(source=source, status='ready', range=selected_range,
                            latest_date=latest, current=summarize(ordered, start, latest),
                            previous=previous, observations=[r for r in ordered if start <= r.date <= latest])
