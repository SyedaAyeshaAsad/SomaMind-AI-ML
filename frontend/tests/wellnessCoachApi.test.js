import {test} from 'node:test'
import assert from 'node:assert/strict'
import {getCoachHealth,getCoachSuggestions,validateCoachResponse,formatCategory} from '../src/services/wellnessCoachApi.js'
const success={status:'success',category:'neck_stiffness',confidence:.8,message:'Classified',recommendations:{move:['a'],reset:['b'],nourish:['c']}}
test('coach prediction uses isolated proxy and original text contract',async()=>{
 const data=await getCoachSuggestions('  neck stiffness  ',{fetchImpl:async(url,opt)=>{
 assert.equal(url,'/api/project1/predict');assert.equal(opt.method,'POST');assert.deepEqual(JSON.parse(opt.body),{text:'neck stiffness'});return new Response(JSON.stringify(success))
 }})
 assert.deepEqual(data,success);assert.equal(formatCategory(data.category),'Neck Stiffness')
})
test('clarification response stays distinct from a recommendation',()=>{
 const response={status:'needs_clarification',message:'Please describe more.'};assert.deepEqual(validateCoachResponse(response),response)
})
test('rejects malformed, unknown category and invalid scores',()=>{
 for(const bad of [{...success,confidence:2},{...success,category:'unrecognized'},{...success,recommendations:{move:[]}},{}])assert.throws(()=>validateCoachResponse(bad))
})
test('empty input and transport error do not fabricate results',async()=>{
 await assert.rejects(getCoachSuggestions('   ',{fetchImpl:async()=>assert.fail('unexpected fetch')}))
 await assert.rejects(getCoachSuggestions('tired',{fetchImpl:async()=>new Response('',{status:503})}))
})
test('coach health cannot confuse the two services',async()=>{
 const good={status:'healthy',message:'SomaMind AI API is running'}
 assert.deepEqual(await getCoachHealth({fetchImpl:async(url)=>{assert.equal(url,'/api/project1/health');return new Response(JSON.stringify(good))}}),good)
 await assert.rejects(getCoachHealth({fetchImpl:async()=>new Response(JSON.stringify({status:'ok',service:'somamind-project2'}))}))
})
test('timeout aborts the request',async()=>{
 await assert.rejects(getCoachSuggestions('tired',{timeoutMs:5,fetchImpl:(_url,{signal})=>new Promise((resolve,reject)=>signal.addEventListener('abort',()=>reject(new Error('aborted')),{once:true}))}),/aborted/)
})
