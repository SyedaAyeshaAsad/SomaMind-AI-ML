from datetime import date
import unittest
from fastapi.testclient import TestClient
from backend.app.app import create_app
from backend.app.schemas import DailyMeasurement
from backend.app.services.overview import build_overview, sample_history


class OverviewTests(unittest.TestCase):
    def test_sample_is_deterministic_and_has_gaps(self):
        rows = sample_history()
        self.assertEqual(rows, sample_history())
        self.assertEqual(len(rows), 39)
        self.assertEqual(rows[0].date, date(2026, 5, 20))
        self.assertEqual(rows[-1].date, date(2026, 6, 30))

    def test_calendar_window_and_comparison(self):
        r = build_overview('sample', '14')
        self.assertEqual(r.current.start, date(2026, 6, 17))
        self.assertEqual(r.current.end, date(2026, 6, 30))
        self.assertEqual(r.current.recorded_days, 13)
        self.assertEqual(r.current.calendar_days, 14)
        self.assertEqual(r.previous.start, date(2026, 6, 3))
        self.assertEqual(r.previous.end, date(2026, 6, 16))
        self.assertEqual(r.previous.recorded_days, 13)
        self.assertAlmostEqual(r.current.daily_steps, sum(x.daily_steps for x in r.observations) / 13)

    def test_all_has_no_preceding_period(self):
        r = build_overview('sample', 'all')
        self.assertIsNone(r.previous)
        self.assertEqual(r.current.calendar_days, 42)
        self.assertEqual(r.current.recorded_days, 39)

    def test_local_unconnected_and_empty_distinguished(self):
        self.assertEqual(build_overview('local', '14').status, 'not_connected')
        r = build_overview('local', '14', lambda: [])
        self.assertEqual(r.status, 'empty')
        self.assertIsNone(r.current)
        self.assertEqual(r.observations, [])

    def test_local_reader_used_only_for_local_source(self):
        def fail():
            raise AssertionError('Sample must not read local data')
        self.assertEqual(build_overview('sample', '7', fail).status, 'ready')

    def test_local_order_preserved_and_zero_not_missing(self):
        def row(day, steps):
            return DailyMeasurement(date=day, daily_steps=steps, sleep_score=0, stress_score=0)
        rows = [row('2026-03-08', 0), row('2026-03-01', 10)]
        r = build_overview('local', '7', lambda: rows)
        self.assertEqual(r.current.daily_steps, 0)
        self.assertEqual(r.previous.daily_steps, 10)
        self.assertEqual(r.current.recorded_days, 1)
        self.assertEqual(r.current.sleep_score, 0)
        self.assertEqual(rows[0].date, date(2026, 3, 8))

    def test_no_previous_observations(self):
        r = build_overview('local', '7', lambda: sample_history()[-1:])
        self.assertEqual(r.previous.recorded_days, 0)
        self.assertIsNone(r.previous.daily_steps)

    def test_duplicate_dates_rejected(self):
        row = sample_history()[0]
        with self.assertRaises(ValueError):
            build_overview('local', 'all', lambda: [row, row])

    def test_api_query_validation_and_shape(self):
        with TestClient(create_app()) as client:
            r = client.get('/api/project2/overview?source=sample&range=7')
            self.assertEqual(r.status_code, 200)
            body = r.json()
            self.assertEqual(body['source'], 'sample')
            self.assertEqual(body['range'], '7')
            self.assertEqual(body['current']['recorded_days'], 6)
            self.assertEqual(set(body['observations'][0]), {'date','daily_steps','sleep_score','stress_score'})
            for params in ('source=external','range=0','range=60'):
                self.assertEqual(client.get('/api/project2/overview?' + params).status_code, 422)

    def test_local_reader_dependency_in_api(self):
        with TestClient(create_app(lambda: sample_history()[-1:])) as client:
            body = client.get('/api/project2/overview?source=local&range=all').json()
            self.assertEqual(body['source'], 'local')
            self.assertEqual(body['current']['recorded_days'], 1)


if __name__ == '__main__':
    unittest.main()
