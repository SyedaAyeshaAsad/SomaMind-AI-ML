import {validEntry} from './dailyLog.js'
export const STATUS_LABELS={flagged:'Deviation flagged',not_flagged:'No deviation flagged',indeterminate:'Indeterminate',insufficient_history:'Insufficient history'}
export const FEATURE_LABELS={daily_steps:'Daily steps',sleep_score:'Sleep score',stress_score:'Stress score'}
export const FEATURE_STATUS={scored:'Assessed',zero_mad_match:'Matches constant baseline',zero_mad_change:'Changed; score undefined',insufficient_history:'Not enough history'}
const finiteOrNull=x=>x===null||Number.isFinite(x)
export function validateAnalysis(data,request) {
  const p=data?.population,h=data?.personal
  if(data?.history_source!==request.history_source||!validEntry(data.observation)||
     Object.keys(request.observation).some(k=>data.observation[k]!==request.observation[k])||
     !p||!Number.isInteger(p.cluster)||p.cluster<0||p.cluster>3||typeof p.cluster_label!=='string'||
     ![p.anomaly_score,p.threshold,p.decision_function].every(Number.isFinite)||
     Math.abs(p.threshold-0.5785098123711094)>1e-12||Math.abs(p.anomaly_score+p.decision_function-p.threshold)>1e-12||
     p.flagged!==(p.decision_function<0)||
     !h||!Object.hasOwn(STATUS_LABELS,h.status)||!Number.isInteger(h.history_count)||h.history_count<0||h.history_count>30||
     h.min_history!==14||h.max_history!==30||h.lookback_days!==60||h.threshold!==3.5||
     h.flagged!==(h.status==='flagged'?true:h.status==='not_flagged'?false:null)||
     !Array.isArray(h.features)||h.features.length!==3||!h.features.every((f,i)=>f.feature===Object.keys(FEATURE_LABELS)[i]&&
       Number.isFinite(f.value)&&[f.median,f.mad,f.difference,f.robust_z].every(finiteOrNull)&&
       [true,false,null].includes(f.flagged)&&Object.hasOwn(FEATURE_STATUS,f.status)&&['above','below','equal','unknown'].includes(f.direction))) {
    throw new Error('Unexpected analysis response')
  }
  return data
}
export function analysisError(error){
  if(error.status===503)return 'Analysis unavailable. Verify the frozen model artifacts and approved runtime using the backend instructions. No substitute result is shown.'
  if(error.status===422)return 'Check the date and all three measurements.'
  return 'Analysis could not be completed. Check the API connection and try again. No measurement was saved.'
}
