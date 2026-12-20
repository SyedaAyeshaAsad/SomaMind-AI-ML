// Display-only copy. Original cluster IDs, labels, scores and validation stay unchanged.
import { metricNumber } from './overview.js'

const patterns = {
  0: { title:'Higher-stress days', short:'Higher stress', description:'These days had higher reported stress than the other observed patterns.' },
  1: { title:'Fewer steps, higher sleep scores', short:'Fewer steps / higher sleep', description:'These days had fewer recorded steps and higher sleep scores than the other observed patterns.' },
  2: { title:'Lower sleep score days', short:'Lower sleep score', description:'These days had lower sleep scores than the other observed patterns.' },
  3: { title:'More steps, lower stress', short:'More steps / lower stress', description:'These days had more recorded steps and lower reported stress than the other observed patterns.' },
}
export function patternCopy(id, originalLabel='Daily pattern') {
  return patterns[id] ?? { title:originalLabel, short:originalLabel, description:'A recurring combination of daily measurements.' }
}
export function comparisonText(current, previous, metric) {
  if (current == null || previous == null) return 'No earlier period to compare'
  const difference = Math.round((current-previous)*10**metric.digits)/10**metric.digits
  if (difference===0) return 'About the same as the previous period'
  const magnitude=Math.abs(difference)
  const unit=metric.key==='daily_steps'?(magnitude===1?'step':'steps'):(magnitude===1?'point':'points')
  return `${metricNumber(magnitude,metric.digits)} ${unit} ${difference>0?'higher':'lower'} than the previous period`
}
export const PERSONAL_COPY={
  flagged:{title:'Different from the usual routine',description:'At least one measurement was unusual compared with earlier records.'},
  not_flagged:{title:'Within the usual variation',description:'None of the three measurements stood out compared with earlier records.'},
  indeterminate:{title:'Some changes could not be assessed',description:'At least one measurement changed after a period with no recorded variation. Not all comparisons can be assessed.'},
  insufficient_history:{title:'More daily records needed',description:'There are not enough earlier recorded days to compare this day with your usual routine.'},
}
export function personalCopy(status, source) {
  const copy=PERSONAL_COPY[status]
  if(source==='sample')return {...copy,description:copy.description.replace('your usual routine','the sample routine')}
  return copy
}
export function featureCopy(feature) {
  if(feature.status==='insufficient_history')return 'Not enough earlier records'
  if(feature.flagged===true)return feature.direction==='above'?'Unusually high':feature.direction==='below'?'Unusually low':'Unusual compared with earlier records'
  if(feature.flagged===false)return 'Within usual variation'
  if(feature.status==='zero_mad_change')return 'Changed, but cannot assess how unusual'
  return 'Comparison unavailable'
}
export function readinessCopy(status) {
  return status==='ready'?'Ready to check days':status==='unavailable'?'Day check unavailable':'Checked when you request insights'
}
