import {test} from 'node:test'
import assert from 'node:assert/strict'
import {patternCopy,comparisonText,personalCopy,featureCopy,readinessCopy} from '../src/wellnessCopy.js'
import {METRICS} from '../src/overview.js'
import {PAGES,pageHref} from '../src/navigation.js'

test('friendly wording maps to original cluster numbers without changing identity',()=>{
 assert.deepEqual([0,1,2,3].map(n=>patternCopy(n).title),['Higher-stress days','Fewer steps, higher sleep scores','Lower sleep score days','More steps, lower stress'])
 assert.equal(patternCopy(7,'Original').title,'Original')
})
test('numeric differences state direction and units, not good or bad',()=>{
 assert.equal(comparisonText(7300,7000,METRICS[0]),'300 steps higher than the previous period')
 assert.equal(comparisonText(30,40,METRICS[2]),'10.0 points lower than the previous period')
 assert.equal(comparisonText(20,20,METRICS[2]),'About the same as the previous period')
 assert.equal(comparisonText(20,null,METRICS[2]),'No earlier period to compare')
 assert.equal(comparisonText(0,0,METRICS[0]),'About the same as the previous period')
})
test('personal copy distinguishes all four states and sample identity',()=>{
 for(const status of ['flagged','not_flagged','indeterminate','insufficient_history'])assert.ok(personalCopy(status,'local').title)
 assert.match(personalCopy('insufficient_history','sample').description,/sample routine/)
 assert.notEqual(personalCopy('indeterminate','local').title,personalCopy('not_flagged','local').title)
})
test('feature copy preserves null, zero-MAD and statistical flag semantics',()=>{
 assert.equal(featureCopy({status:'scored',direction:'above',flagged:true}),'Unusually high')
 assert.equal(featureCopy({status:'scored',direction:'below',flagged:true}),'Unusually low')
 assert.equal(featureCopy({status:'zero_mad_match',flagged:false}),'Within usual variation')
 assert.equal(featureCopy({status:'zero_mad_change',flagged:null}),'Changed, but cannot assess how unusual')
 assert.equal(featureCopy({status:'insufficient_history',flagged:null}),'Not enough earlier records')
})
test('friendly navigation preserves existing stable hash routes',()=>{
 assert.deepEqual(PAGES.map(p=>p.label),['Wellness Coach','My Wellness','Wellness Patterns','Daily Log','Daily Insights'])
 assert.equal(pageHref('unusual-day'),'#/unusual-day')
 assert.equal(readinessCopy('unavailable'),'Day check unavailable')
})
