import {test} from 'node:test'
import assert from 'node:assert/strict'
import {localToday,blankEntry,entryToForm,parseEntry,validateLog,mutationError} from '../src/dailyLog.js'
import {getDailyLog,createDailyEntry,updateDailyEntry,deleteDailyEntry} from '../src/services/api.js'
const row={date:'2025-03-01',daily_steps:6500,sleep_score:75.5,stress_score:30}
const form=entryToForm(row)
const today='2025-03-10'
const response=(body,status=200)=>new Response(body===null?null:JSON.stringify(body),{status})

test('local calendar date and blank form do not default to zero',()=>{
 assert.equal(localToday(new Date(2025,2,1,23,59)),'2025-03-01')
 assert.deepEqual(blankEntry(today),{date:today,daily_steps:'',sleep_score:'',stress_score:''})
})
test('numeric validation preserves zero and fractional scores',()=>{
 assert.deepEqual(parseEntry(form,today),row)
 assert.deepEqual(parseEntry({...form,daily_steps:'0',sleep_score:'0',stress_score:'0'},today),{date:row.date,daily_steps:0,sleep_score:0,stress_score:0})
})
test('rejects invalid date, blank values, out of range values',()=>{
 for(const patch of [{date:'2025-02-30'},{date:'2025-03-11'},{date:'1899-12-31'},{daily_steps:''},{daily_steps:'1.2'},{daily_steps:'-1'},{daily_steps:'1000001'},{sleep_score:'101'},{stress_score:'NaN'},{stress_score:' '}]) {
  assert.throws(()=>parseEntry({...form,...patch},today))
 }
})
test('log requires ordered distinct validated rows and local source',()=>{
 assert.deepEqual(validateLog({source:'local',observations:[]}),{source:'local',observations:[]})
 for(const value of [{source:'sample',observations:[row]},{source:'local',observations:[row,row]},{source:'local',observations:[{...row,daily_steps:-1}]}])assert.throws(()=>validateLog(value))
})
test('list uses no-store GET and correct endpoint',async()=>{
 const data={source:'local',observations:[row]}
 const r=await getDailyLog({base:'',fetchImpl:async(url,opt)=>{
  assert.equal(url,'/api/project2/daily-log');assert.equal(opt.method,'GET');assert.equal(opt.cache,'no-store')
  return response(data)
 }})
 assert.deepEqual(r,data)
})
test('create and update use JSON requests, delete handles 204',async()=>{
 for(const [operation,path,method] of [[createDailyEntry.bind(null,row),'/daily-log','POST'],[updateDailyEntry.bind(null,row.date,row),'/daily-log/2025-03-01','PUT'],[deleteDailyEntry.bind(null,row.date),'/daily-log/2025-03-01','DELETE']]){
  const result=await operation({base:'',fetchImpl:async(url,opt)=>{
   assert.equal(url,'/api/project2'+path);assert.equal(opt.method,method)
   if(method==='DELETE'){assert.equal(opt.body,undefined);return response(null,204)}
   assert.equal(opt.headers['Content-Type'],'application/json');assert.deepEqual(JSON.parse(opt.body),row)
   return response(row,method==='POST'?201:200)
  }})
  if(method!=='DELETE')assert.deepEqual(result,row)
 }
})
test('conflicts and ambiguous failures have truthful messages',async()=>{
 await assert.rejects(createDailyEntry(row,{fetchImpl:async()=>response({},409)}),e=>e.status===409&&mutationError(e).includes('already'))
 assert.match(mutationError(new Error('timeout')),/Reload/)
 await assert.rejects(updateDailyEntry(row.date,row,{fetchImpl:async()=>response({...row,date:'2025-03-03'})}),/Unexpected/)
})
