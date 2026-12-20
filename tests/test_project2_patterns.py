import copy
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from fastapi.testclient import TestClient
from backend.app.app import create_app
from backend.app.services.patterns import (
    SNAPSHOT, SNAPSHOT_SHA256, METADATA_SHA256, PROFILE_KEYS,
    load_patterns, validate_snapshot, export_snapshot, sha256,
)


class PatternTests(unittest.TestCase):
    def setUp(self):
        self.payload = json.loads(SNAPSHOT.read_bytes())

    def test_snapshot_matches_digest(self):
        self.assertEqual(sha256(SNAPSHOT.read_bytes()), SNAPSHOT_SHA256)
        self.assertEqual(load_patterns().metadata_sha256, METADATA_SHA256)

    def test_original_frozen_profiles(self):
        p = load_patterns()
        self.assertEqual((p.observations,p.participants,p.n_clusters),(782,25,4))
        self.assertEqual([x.observations for x in p.profiles],[177,252,169,184])
        self.assertEqual([x.participants for x in p.profiles],[21,23,21,17])
        self.assertAlmostEqual(sum(x.share for x in p.profiles),1)
        self.assertAlmostEqual(p.profiles[0].stress_score,72.36158192090396)
        self.assertAlmostEqual(p.profiles[3].daily_steps,15486.217391304348)

    def test_invalid_aggregate_rejected(self):
        for key,value in [('cluster',1),('share',.5),('participants',26),('sleep_score',101),('observations',1),('stress_score',float('nan'))]:
            with self.subTest(key=key):
                d=copy.deepcopy(self.payload)
                d['profiles'][0][key]=value
                with self.assertRaises(ValueError): validate_snapshot(d)

    def test_non_development_or_wrong_digest_rejected(self):
        for key,value in [('source','held_out'),('metadata_sha256','0'*64)]:
            d=copy.deepcopy(self.payload);d[key]=value
            with self.assertRaises(ValueError): validate_snapshot(d)

    def test_profile_allowlist_rejects_participant_id(self):
        d=copy.deepcopy(self.payload);d['profiles'][0]['participant_id']='1'
        with self.assertRaises(ValueError): validate_snapshot(d)

    def test_tampered_snapshot_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'snapshot.json';p.write_bytes(SNAPSHOT.read_bytes()+b' ')
            with self.assertRaisesRegex(ValueError,'integrity'): load_patterns(p)

    def test_export_rejects_unrecognized_freeze(self):
        with self.assertRaisesRegex(ValueError,'freeze'):
            export_snapshot(b'{}',b'{}')

    def test_api_exposes_only_aggregate(self):
        with TestClient(create_app(local_reader=lambda: self.fail('local reader called'))) as client:
            response=client.get('/api/project2/patterns')
            self.assertEqual(response.status_code,200)
            self.assertEqual(response.json(),self.payload)
            self.assertEqual(set(response.json()['profiles'][0]),set(PROFILE_KEYS))
            self.assertEqual(client.post('/api/project2/patterns').status_code,405)

    def test_api_missing_snapshot_fails_closed(self):
        with patch('backend.app.app.load_patterns',side_effect=FileNotFoundError):
            with TestClient(create_app()) as client:
                self.assertEqual(client.get('/api/project2/patterns').status_code,503)

    def test_api_invalid_snapshot_fails_closed(self):
        with patch('backend.app.app.load_patterns',side_effect=ValueError):
            with TestClient(create_app()) as client:
                self.assertEqual(client.get('/api/project2/patterns').status_code,503)
