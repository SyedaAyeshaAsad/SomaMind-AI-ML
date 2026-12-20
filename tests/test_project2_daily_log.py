from datetime import date, timedelta
from pathlib import Path
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from fastapi.testclient import TestClient

from backend.app.app import create_app
from backend.app.schemas import DailyLogEntry
from backend.app.services.daily_log import DailyLogStore, DuplicateDate

BASE='/api/project2/daily-log'
ROW={'date':'2025-03-01','daily_steps':6500,'sleep_score':75.5,'stress_score':30}


class DailyLogTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.path=Path(self.temp.name)/'new'/'daily.sqlite3'
        self.client=TestClient(create_app(db_path=self.path))

    def tearDown(self):
        self.client.close()
        self.temp.cleanup()

    def post(self, **patch):
        return self.client.post(BASE,json={**ROW,**patch})

    def test_lazy_storage_and_empty_overview(self):
        self.assertFalse(self.path.exists())
        self.assertEqual(self.client.get('/api/project2/overview?source=sample').status_code,200)
        self.assertFalse(self.path.exists())
        self.assertEqual(self.client.get(BASE).json(),{'source':'local','observations':[]})
        self.assertTrue(self.path.exists())
        self.assertEqual(self.client.get('/api/project2/overview?source=local').json()['status'],'empty')

    def test_create_and_persist_new_app(self):
        r=self.post()
        self.assertEqual(r.status_code,201)
        self.assertEqual(r.json(),ROW)
        with TestClient(create_app(db_path=self.path)) as second:
            self.assertEqual(second.get(BASE).json()['observations'],[ROW])
        self.assertEqual(self.client.get(BASE).headers['cache-control'],'no-store')

    def test_duplicate_rejected_no_overwrite(self):
        self.post()
        self.assertEqual(self.post(daily_steps=100).status_code,409)
        self.assertEqual(self.client.get(BASE).json()['observations'],[ROW])

    def test_update_values_and_date(self):
        self.post()
        new={**ROW,'date':'2025-03-02','daily_steps':100,'sleep_score':0,'stress_score':0}
        r=self.client.put(BASE+'/2025-03-01',json=new)
        self.assertEqual(r.status_code,200)
        self.assertEqual(r.json(),new)
        self.assertEqual(self.client.get(BASE).json()['observations'],[new])

    def test_update_collision_rolls_back(self):
        self.post()
        self.post(date='2025-03-02',daily_steps=1)
        before=self.client.get(BASE).json()
        self.assertEqual(self.client.put(BASE+'/2025-03-01',json={**ROW,'date':'2025-03-02'}).status_code,409)
        self.assertEqual(self.client.get(BASE).json(),before)

    def test_missing_update_and_delete(self):
        self.assertEqual(self.client.put(BASE+'/2025-03-01',json=ROW).status_code,404)
        self.assertEqual(self.client.delete(BASE+'/2025-03-01').status_code,404)

    def test_delete_is_persistent(self):
        self.post()
        r=self.client.delete(BASE+'/2025-03-01')
        self.assertEqual(r.status_code,204)
        self.assertEqual(r.content,b'')
        self.assertEqual(DailyLogStore(self.path).list(),[])
        self.assertEqual(self.client.get('/api/project2/overview?source=local').json()['status'],'empty')

    def test_invalid_inputs_rejected(self):
        for patch in [{'daily_steps':-1},{'daily_steps':1.2},{'daily_steps':'4'},{'daily_steps':True},
                      {'daily_steps':1000001},{'sleep_score':101},{'sleep_score':'5'},{'stress_score':True},
                      {'stress_score':-1},{'date':'2025-02-30'},{'date':'1899-12-31'},
                      {'date':(date.today()+timedelta(days=1)).isoformat()},{'date':1730000000},
                      {'date':'2025-03-01T00:00:00'},{'extra':1},{'sleep_score':None}]:
            with self.subTest(patch=patch):
                self.assertEqual(self.post(**patch).status_code,422)
        self.assertEqual(self.client.get(BASE).json()['observations'],[])

    def test_nonfinite_json_rejected(self):
        r=self.client.post(BASE,content='{"date":"2025-03-01","daily_steps":1,"sleep_score":NaN,"stress_score":1}',headers={'Content-Type':'application/json'})
        self.assertEqual(r.status_code,422)

    def test_order_and_overview_uses_db_not_sample(self):
        self.post(date='2025-03-03',daily_steps=0,sleep_score=0,stress_score=0)
        self.post(daily_steps=100)
        self.assertEqual([x['date'] for x in self.client.get(BASE).json()['observations']],['2025-03-01','2025-03-03'])
        body=self.client.get('/api/project2/overview?source=local&range=all').json()
        self.assertEqual(body['current']['recorded_days'],2)
        self.assertEqual(body['current']['calendar_days'],3)
        self.assertEqual(body['current']['daily_steps'],50)
        self.assertEqual(self.client.get('/api/project2/overview?source=sample&range=all').json()['current']['recorded_days'],39)

    def test_foreign_origins_and_content_type_rejected(self):
        self.assertEqual(self.client.post(BASE,json=ROW,headers={'Origin':'https://example.org'}).status_code,403)
        self.assertEqual(self.client.post(BASE,content='test',headers={'Content-Type':'text/plain'}).status_code,415)
        self.assertEqual(self.client.post(BASE,json=ROW,headers={'Origin':'http://127.0.0.1:5174'}).status_code,201)
        self.assertEqual(self.client.delete(BASE+'/2025-03-01',headers={'Origin':'null'}).status_code,403)

    def test_local_preflight_and_foreign_host(self):
        r=self.client.options(BASE,headers={'Origin':'http://localhost:5174','Access-Control-Request-Method':'PUT','Access-Control-Request-Headers':'content-type'})
        self.assertEqual(r.status_code,200)
        self.assertEqual(self.client.get(BASE,headers={'Host':'evil.example'}).status_code,400)

    def test_unavailable_database(self):
        bad=Path(self.temp.name)/'not_dir';bad.write_text('file')
        with TestClient(create_app(db_path=bad/'x.db')) as client:
            self.assertEqual(client.get(BASE).status_code,503)
            self.assertEqual(client.get('/api/project2/overview?source=local').status_code,503)
            self.assertEqual(client.get('/api/project2/overview?source=sample').status_code,200)

    def test_disconnected_factory(self):
        with TestClient(create_app()) as client:
            self.assertEqual(client.get(BASE).status_code,503)

    def test_concurrent_duplicate_writes(self):
        store=DailyLogStore(self.path)
        entry=DailyLogEntry.model_validate(ROW)
        def attempt(_):
            try:
                store.create(entry)
                return 'created'
            except DuplicateDate:
                return 'duplicate'
        with ThreadPoolExecutor(max_workers=2) as pool:
            self.assertCountEqual(list(pool.map(attempt,range(2))),['created','duplicate'])
        self.assertEqual(store.list(),[entry])
