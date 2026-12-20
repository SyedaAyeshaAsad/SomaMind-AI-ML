import {test} from 'node:test'
import assert from 'node:assert/strict'
import {analyzeDay,getModelReadiness} from '../src/services/api.js'
import {validateAnalysis,analysisError} from '../src/analysis.js'
const request={history_source:'sample',observation:{date:'2026-06-30',daily_steps:6500,sleep_score:75,stress_score:30}}
const threshold=.5785098123711094
const data={...request,population:{cluster:1,cluster_label:'Lower activity, higher sleep score days',anomaly_score:threshold-.02,threshold,decision_function:.02,flagged:false},
personal:{status:'insufficient_history',flagged:null,history_count:3,min_history:14,max_history:30,lookback_days:60,threshold:3.5,
features:['daily_steps','sleep_score','stress_score'].map(feature=>({feature,value:request.observation[feature],median:null,mad:null,difference:null,robust_z:null,direction:'unknown',status:'insufficient_history',flagged:null}))}}
test('validates unavailable personal result without substituting zero',()=>{assert.equal(validateAnalysis(data,request).personal.features[0].robust_z,null)})
test('rejects invalid source and stale input',()=>{
 assert.throws(()=>validateAnalysis({...data,history_source:'local'},request))
 assert.throws(()=>validateAnalysis({...data,observation:{...data.observation,daily_steps:100}},request))
})
test('rejects incompatible threshold, reversed flag and personal status',()=>{
 assert.throws(()=>validateAnalysis({...data,population:{...data.population,threshold:.5}},request))
 assert.throws(()=>validateAnalysis({...data,population:{...data.population,flagged:true}},request))
 assert.throws(()=>validateAnalysis({...data,personal:{...data.personal,flagged:false}},request))
})
test('analysis POST uses input only and handles response',async()=>{
 const actual=await analyzeDay(request,{base:'',fetchImpl:async(url,opt)=>{
 assert.equal(url,'/api/project2/analyze');assert.equal(opt.method,'POST');assert.deepEqual(JSON.parse(opt.body),request)
 return new Response(JSON.stringify(data))
 }})
 assert.deepEqual(actual,data)
})
test('unavailable model never fabricates result',async()=>{
 await assert.rejects(analyzeDay(request,{fetchImpl:async()=>new Response('',{status:503})}),e=>e.status===503&&analysisError(e).includes('No substitute'))
})
test('model readiness is separate from connectivity',async()=>{
 const value={status:'not_checked',message:'Original checks pending'}
 assert.deepEqual(await getModelReadiness({fetchImpl:async()=>new Response(JSON.stringify(value))}),value)
 await assert.rejects(getModelReadiness({fetchImpl:async()=>new Response('{}')}),/Unexpected/)
})
