import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {validatePatterns,patternValue,patternScale} from '../src/patterns.js'
import {getPatterns} from '../src/services/api.js'
const payload=JSON.parse(readFileSync(new URL('../../backend/app/data/development_patterns.json',import.meta.url),'utf8'))

test('accepts frozen development pattern aggregate',()=>assert.deepEqual(validatePatterns(payload),payload))
test('rejects wrong population and feature order',()=>{
 for(const patch of [{source:'held_out'},{feature_columns:['sleep_score','daily_steps','stress_score']},{observations:268}]) {
  assert.throws(()=>validatePatterns({...payload,...patch}),/Unexpected/)
 }
})
test('rejects invalid counts, score bounds and cluster ordering',()=>{
 for(const patch of [{share:.99},{sleep_score:101},{observations:0},{cluster:1},{participants:26}]) {
  const d=structuredClone(payload);Object.assign(d.profiles[0],patch)
  assert.throws(()=>validatePatterns(d),/Unexpected/)
 }
})
test('bars represent percentages and original measurement units',()=>{
 assert.ok(Math.abs(patternValue(payload.profiles[0],'share')-22.6342710997442)<1e-10)
 assert.equal(patternValue(payload.profiles[0],'stress_score'),72.36158192090396)
 assert.equal(patternScale(payload.profiles,'daily_steps'),16000)
 assert.equal(patternScale(payload.profiles,'sleep_score'),100)
 assert.equal(patternScale(payload.profiles,'share'),100)
})
test('fetches namespaced read-only patterns endpoint',async()=>{
 let url,method
 const r=await getPatterns({base:'',fetchImpl:async(u,opts)=>{url=u;method=opts.method;return new Response(JSON.stringify(payload))}})
 assert.equal(url,'/api/project2/patterns');assert.equal(method,'GET');assert.deepEqual(r,payload)
})
test('bad response and transport error do not fabricate profiles',async()=>{
 await assert.rejects(getPatterns({fetchImpl:async()=>new Response('{}')}),/Unexpected/)
 await assert.rejects(getPatterns({fetchImpl:async()=>new Response('',{status:503})}),/HTTP 503/)
})
