import {test} from 'node:test'
import assert from 'node:assert/strict'
import {dayNumber,dateLabel,metricNumber,signedDifference,splitSeries,yMaximum} from '../src/overview.js'
import {getOverview} from '../src/services/api.js'

test('calendar days use UTC across daylight saving',()=>{
  assert.equal(dayNumber('2026-03-30')-dayNumber('2026-03-29'),1)
  assert.equal(dateLabel('2026-06-30',true),'30 Jun 2026')
})
test('gaps split series, zero remains valid and original order unchanged',()=>{
 const rows=[{date:'2026-06-04',daily_steps:4},{date:'2026-06-01',daily_steps:0},{date:'2026-06-02',daily_steps:2}]
 const segments=splitSeries(rows,'daily_steps')
 assert.deepEqual(segments.map(s=>s.map(p=>p.value)),[[0,2],[4]])
 assert.equal(rows[0].date,'2026-06-04')
})
test('missing values stop line rather than adding zero',()=>{
 const rows=[{date:'2026-06-01',sleep_score:80},{date:'2026-06-02',sleep_score:null},{date:'2026-06-03',sleep_score:82}]
 assert.equal(splitSeries(rows,'sleep_score').length,2)
})
test('metric display and deltas distinguish zero and unavailable',()=>{
 assert.equal(metricNumber(null),'—'); assert.equal(metricNumber(0),'0')
 assert.equal(signedDifference(100,50,0),'+50'); assert.equal(signedDifference(50,100,0),'−50')
 assert.equal(signedDifference(0,0,1),'0.0'); assert.equal(signedDifference(1,null,1),null)
})
test('chart score scale fixed and steps adapt',()=>{
 assert.equal(yMaximum([{daily_steps:10500}],'daily_steps'),11000)
 assert.equal(yMaximum([],'daily_steps'),1000); assert.equal(yMaximum([],'sleep_score'),100)
})
test('overview fetch encodes range/source and accepts explicit empty',async()=>{
 const body={source:'local',range:'7',status:'empty',observations:[]};let url
 const r=await getOverview('local','7',{base:'',fetchImpl:async u=>{url=u; return new Response(JSON.stringify(body))}})
 assert.equal(url,'/api/project2/overview?source=local&range=7');assert.deepEqual(r,body)
})
test('mismatched or malformed response rejected',async()=>{
 await assert.rejects(getOverview('sample','7',{fetchImpl:async()=>new Response(JSON.stringify({source:'local',range:'7',status:'empty',observations:[]}))}),/Unexpected/)
 await assert.rejects(getOverview('sample','7',{fetchImpl:async()=>new Response(JSON.stringify({source:'sample',range:'7',status:'ready',observations:[]}))}),/Unexpected/)
})
