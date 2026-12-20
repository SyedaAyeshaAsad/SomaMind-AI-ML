import unittest
from fastapi.testclient import TestClient
from backend.app.app import create_app


class Project2APITests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(create_app())

    def tearDown(self):
        self.client.close()

    def test_health_contract(self):
        response = self.client.get('/api/project2/health')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {'status': 'ok', 'service': 'somamind-project2',
                                           'api_version': '1', 'model_status': 'not_checked'})

    def test_no_accidental_project1_route(self):
        self.assertEqual(self.client.post('/predict', json={'text': 'test'}).status_code, 404)

    def test_health_read_only(self):
        self.assertEqual(self.client.post('/api/project2/health').status_code, 405)

    def test_local_frontend_origin(self):
        for origin in ('http://localhost:5174', 'http://127.0.0.1:5174'):
            r = self.client.get('/api/project2/health', headers={'Origin': origin})
            self.assertEqual(r.headers.get('access-control-allow-origin'), origin)

    def test_foreign_origin_not_allowed(self):
        r = self.client.get('/api/project2/health', headers={'Origin': 'https://example.org'})
        self.assertNotIn('access-control-allow-origin', r.headers)

    def test_openapi_namespace(self):
        self.assertEqual(set(self.client.get('/openapi.json').json()['paths']), {'/api/project2/health', '/api/project2/overview', '/api/project2/patterns', '/api/project2/daily-log', '/api/project2/daily-log/{original_date}', '/api/project2/model-readiness', '/api/project2/analyze'})

    def test_mutating_preflight_from_local_origin(self):
        r = self.client.options('/api/project2/health', headers={'Origin': 'http://localhost:5174',
                                            'Access-Control-Request-Method': 'POST'})
        self.assertEqual(r.status_code, 200)


if __name__ == '__main__':
    unittest.main()
