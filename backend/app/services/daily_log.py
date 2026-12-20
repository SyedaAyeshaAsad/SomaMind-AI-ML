"""Private, local-only SQLite store. No research or ML inputs."""
from contextlib import contextmanager, closing
from datetime import date
import os
from pathlib import Path
import sqlite3

from ..schemas import DailyLogEntry

DEFAULT_DB = Path(__file__).resolve().parents[3] / 'local_data' / 'project2_daily_log.sqlite3'


def configured_db_path() -> Path:
    return Path(os.environ.get('SOMAMIND_PROJECT2_DB_PATH') or DEFAULT_DB).expanduser().resolve()


class DuplicateDate(ValueError):
    pass


class MissingDate(ValueError):
    pass


class DailyLogStore:
    """One connection and transaction per operation, date as primary key."""

    def __init__(self, path: Path):
        self.path = Path(path)

    @contextmanager
    def connection(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with closing(sqlite3.connect(self.path, timeout=5)) as conn:
            conn.row_factory = sqlite3.Row
            with conn:
                conn.execute('''CREATE TABLE IF NOT EXISTS daily_log (
                    date TEXT NOT NULL PRIMARY KEY
                        CHECK(length(date) = 10 AND date >= '1900-01-01'),
                    daily_steps INTEGER NOT NULL
                        CHECK(typeof(daily_steps) = 'integer' AND daily_steps BETWEEN 0 AND 1000000),
                    sleep_score REAL NOT NULL
                        CHECK(typeof(sleep_score) IN ('integer','real') AND sleep_score BETWEEN 0 AND 100),
                    stress_score REAL NOT NULL
                        CHECK(typeof(stress_score) IN ('integer','real') AND stress_score BETWEEN 0 AND 100)
                )''')
                yield conn

    @staticmethod
    def values(entry: DailyLogEntry):
        return entry.date.isoformat(), entry.daily_steps, entry.sleep_score, entry.stress_score

    def list(self) -> list[DailyLogEntry]:
        with self.connection() as conn:
            rows = conn.execute('SELECT date, daily_steps, sleep_score, stress_score FROM daily_log ORDER BY date').fetchall()
        return [DailyLogEntry.model_validate(dict(row)) for row in rows]

    def create(self, entry: DailyLogEntry) -> DailyLogEntry:
        try:
            with self.connection() as conn:
                conn.execute('INSERT INTO daily_log (date, daily_steps, sleep_score, stress_score) VALUES (?,?,?,?)', self.values(entry))
        except sqlite3.IntegrityError as exc:
            if exc.sqlite_errorcode in (sqlite3.SQLITE_CONSTRAINT_PRIMARYKEY, sqlite3.SQLITE_CONSTRAINT_UNIQUE):
                raise DuplicateDate('A measurement already exists for that date') from None
            raise
        return entry

    def update(self, original_date: date, entry: DailyLogEntry) -> DailyLogEntry:
        try:
            with self.connection() as conn:
                cursor = conn.execute('UPDATE daily_log SET date=?, daily_steps=?, sleep_score=?, stress_score=? WHERE date=?',
                                      (*self.values(entry), original_date.isoformat()))
                if cursor.rowcount != 1:
                    raise MissingDate('Measurement not found')
        except sqlite3.IntegrityError as exc:
            if exc.sqlite_errorcode in (sqlite3.SQLITE_CONSTRAINT_PRIMARYKEY, sqlite3.SQLITE_CONSTRAINT_UNIQUE):
                raise DuplicateDate('A measurement already exists for that date') from None
            raise
        return entry

    def delete(self, target_date: date) -> None:
        with self.connection() as conn:
            cursor = conn.execute('DELETE FROM daily_log WHERE date=?', (target_date.isoformat(),))
            if cursor.rowcount != 1:
                raise MissingDate('Measurement not found')
