from datetime import date,timedelta
from pathlib import Path
from unittest.mock import patch, Mock
import tempfile
import unittest
import json
import pandas as pd
from fastapi.testclient import TestClient
from backend.app.app import create_app
from backend.app.schemas import AnalysisRequest, DailyLogEntry
from backend.app.services.analysis import (FrozenAnalyzer, prior_history, adapt_result, verify_receipt,
    require_digest, AnalysisUnavailable, FEATURES, THRESHOLD)
from backend.app.services.patterns import load_patterns

REQUEST={'history_source':'local','observation':{'date':'2026-06-30','daily_steps':6500,'sleep_score':75,'stress_score':30}}
BASE='/api/project2/analyze'

def entry(day,steps=6500):
    return DailyLogEntry(date=day,daily_steps=steps,sleep_score=75,stress_score=30)

def raw_result(current, n, outcome=None):
    status=outcome or ('insufficient_history' if n<14 else 'not_flagged')
    flags=[None]*3 if status in ('insufficient_history','indeterminate') else [status=='flagged',False,False]
    if status=='indeterminate':
        flags=[None,False,False]
    rows=[]
    for f,flag in zip(FEATURES,flags):
        missing=status=='insufficient_history'
        zero=status=='indeterminate' and flag is None
        rows.append(dict(feature=f,value=current[f],median=float('nan') if missing else current[f]-(1 if zero else 0),
            mad=float('nan') if missing else 0 if zero else 1,difference=float('nan') if missing else 1 if zero else 0,
            robust_z=float('nan') if missing or zero else 4 if flag else 0,direction='unknown' if missing else 'above' if zero or flag else 'equal',
            status='insufficient_history' if missing else 'zero_mad_change' if zero else 'scored',
            is_personal_deviation=pd.NA if flag is None else flag))
    return dict(cluster=1,cluster_label=load_patterns().profiles[1].label,
        population_anomaly_score=THRESHOLD+.02,population_decision_function=-.02,
        population_threshold=THRESHOLD,population_flag=True,history_count=n,
        personal_status=status,personal_flag=True if status=='flagged' else False if status=='not_flagged' else pd.NA,
        personal_features=pd.DataFrame(rows))

class FakeInference:
    def __init__(self,outcome=None):
        self.outcome=outcome;self.calls=[]
    def empty_history(self):
        return pd.DataFrame({'participant_id':pd.Series(dtype='string'),'date':pd.Series(dtype='datetime64[ns]'),**{f:pd.Series(dtype=float) for f in FEATURES}})
    def analyze_observation(self,current,history,artifacts):
        self.calls.append((current,history.copy()))
        return raw_result(current,len(history),self.outcome)

class AnalysisTests(unittest.TestCase):
    def setUp(self):
        self.request=AnalysisRequest.model_validate(REQUEST)
    def test_strict_prior_recency_and_cap(self):
        target=self.request.observation.date
        rows=[entry(target+timedelta(days=i)) for i in range(-65,4)]
        h=prior_history(self.request,lambda:rows)
        self.assertEqual(len(h),30)
        self.assertEqual(h[0].date,target-timedelta(days=30))
        self.assertEqual(h[-1].date,target-timedelta(days=1))
        self.assertEqual([x.date for x in prior_history(self.request,lambda:[entry(target-timedelta(days=i)) for i in [61,60,1,0]])],[target-timedelta(days=60),target-timedelta(days=1)])
    def test_sample_never_reads_local(self):
        req=AnalysisRequest.model_validate({**REQUEST,'history_source':'sample'})
        self.assertEqual(len(prior_history(req,lambda:self.fail('Sample reads local'))),30)
    def test_unconnected_and_duplicate(self):
        with self.assertRaises(AnalysisUnavailable): prior_history(self.request,None)
        r=entry(date(2026,6,29))
        with self.assertRaises(AnalysisUnavailable): prior_history(self.request,lambda:[r,r])
    def test_empty_history_and_cache(self):
        fake=FakeInference();loader=Mock(return_value=(fake,object()));a=FrozenAnalyzer(loader)
        self.assertEqual(a.readiness().status,'not_checked')
        result=a.analyze(self.request,lambda:[])
        self.assertEqual(result.personal.status,'insufficient_history')
        self.assertIsNone(result.personal.flagged)
        self.assertTrue(result.population.flagged)
        self.assertEqual(fake.calls[0][0]['participant_id'],'somamind-local-user')
        self.assertEqual(a.readiness().status,'ready')
        a.analyze(self.request,lambda:[])
        loader.assert_called_once()
    def test_null_conversion_and_distinct_statuses(self):
        for status in ('flagged','not_flagged','indeterminate'):
            fake=FakeInference(status)
            a=FrozenAnalyzer(lambda:(fake,object()))
            rows=[entry(self.request.observation.date-timedelta(days=i)) for i in range(1,15)]
            result=a.analyze(self.request,lambda:rows)
            self.assertEqual(result.personal.status,status)
            if status=='indeterminate':
                self.assertIsNone(result.personal.features[0].robust_z)
                self.assertIsNone(result.personal.features[0].flagged)
    def test_score_contract_failure(self):
        raw=raw_result(self.request.observation.model_dump(),0)
        raw['population_flag']=False
        with self.assertRaises(ValueError):adapt_result(self.request,raw,0,pd)
    def test_receipt_mismatch_and_tiny_roundoff(self):
        d={'silhouette':.295,'inertia_per_row':1.31,'checks_passed':True,'held_out_scored':False,'model_fitted':False}
        verify_receipt(d,{**d,'silhouette':.295000000001})
        for patch_ in ({'held_out_scored':True},{'silhouette':.31},{'model_fitted':True}):
            with self.assertRaises(ValueError):verify_receipt(d,{**d,**patch_})
    def test_byte_digest_rejects_modified_file(self):
        import hashlib
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'file';p.write_bytes(b'old')
            require_digest(p,hashlib.sha256(b'old').hexdigest())
            p.write_bytes(b'new')
            with self.assertRaises(ValueError):require_digest(p,hashlib.sha256(b'old').hexdigest())
    def test_unavailable_loader_no_fake_output(self):
        a=FrozenAnalyzer(Mock(side_effect=FileNotFoundError))
        with TestClient(create_app(local_reader=lambda:[],analyzer=a)) as c:
            r=c.post(BASE,json=REQUEST)
            self.assertEqual(r.status_code,503)
            self.assertNotIn('population',r.json())
            self.assertEqual(c.get('/api/project2/model-readiness').json()['status'],'unavailable')
    def test_production_missing_checkpoint_no_loader(self):
        from backend.app.services.analysis import load_verified_inference
        with tempfile.TemporaryDirectory() as tmp, patch('backend.app.services.analysis.ROOT',Path(tmp)):
            with self.assertRaises(FileNotFoundError):load_verified_inference()
    def test_api_does_not_save_or_expose_ids(self):
        with tempfile.TemporaryDirectory() as tmp:
            fake=FakeInference();a=FrozenAnalyzer(lambda:(fake,object()))
            with TestClient(create_app(db_path=Path(tmp)/'log.db',analyzer=a)) as c:
                c.post('/api/project2/daily-log',json=entry(date(2026,6,29)).model_dump(mode='json'))
                before=c.get('/api/project2/daily-log').json()
                r=c.post(BASE,json=REQUEST)
                self.assertEqual(r.status_code,200)
                self.assertEqual(r.json()['personal']['history_count'],1)
                self.assertNotIn('participant_id',r.text)
                self.assertEqual(c.get('/api/project2/daily-log').json(),before)
                self.assertEqual(r.headers['cache-control'],'no-store')
    def test_api_invalid_inputs_and_origin(self):
        a=FrozenAnalyzer(Mock(side_effect=AssertionError))
        with TestClient(create_app(local_reader=lambda:[],analyzer=a)) as c:
            self.assertEqual(c.post(BASE,json={**REQUEST,'history_source':'held_out'}).status_code,422)
            self.assertEqual(c.post(BASE,json={**REQUEST,'observation':{**REQUEST['observation'],'participant_id':'1'}}).status_code,422)
            self.assertEqual(c.post(BASE,json=REQUEST,headers={'Origin':'https://example.org'}).status_code,403)
            self.assertEqual(c.post(BASE,content=json.dumps(REQUEST),headers={'Content-Type':'text/plain'}).status_code,415)
