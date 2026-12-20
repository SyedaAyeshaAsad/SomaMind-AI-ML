import { METRICS } from './overview.js'

export const CLUSTER_COLORS = ['#b77840', '#397e68', '#597ba7', '#7968a2']
export const PATTERN_METRICS = [{key:'share',label:'Day share',digits:1,unit:'%'}, ...METRICS]

export function validatePatterns(data) {
  const valid = data?.source === 'development_only' && data.algorithm === 'K-Means' &&
    data.feature_set === 'A' && data.n_clusters === 4 && data.observations === 782 &&
    data.participants === 25 && Array.isArray(data.feature_columns) &&
    data.feature_columns.join(',') === 'daily_steps,sleep_score,stress_score' &&
    /^[a-f0-9]{64}$/.test(data.metadata_sha256) && Array.isArray(data.profiles) && data.profiles.length === 4 &&
    data.profiles.every((p,i) => p.cluster === i && typeof p.label === 'string' && p.label.length > 0 &&
      Number.isInteger(p.observations) && p.observations > 0 && Number.isInteger(p.participants) &&
      p.participants > 0 && p.participants <= Math.min(data.participants,p.observations) &&
      Number.isFinite(p.share) && Math.abs(p.share-p.observations/data.observations) < 1e-10 &&
      Number.isFinite(p.daily_steps) && p.daily_steps >= 0 &&
      ['sleep_score','stress_score'].every(k=>Number.isFinite(p[k]) && p[k]>=0 && p[k]<=100)) &&
    data.profiles.reduce((sum,p)=>sum+p.observations,0) === data.observations
  if (!valid) throw new Error('Unexpected development pattern response')
  return data
}

export function patternValue(profile, key) {
  return key === 'share' ? profile.share * 100 : profile[key]
}

export function patternScale(profiles, key) {
  if (key !== 'daily_steps') return 100
  return Math.max(1000,Math.ceil(Math.max(...profiles.map(p=>p.daily_steps))/1000)*1000)
}
