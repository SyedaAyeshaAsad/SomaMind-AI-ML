export const MIN_LOG_DATE='1900-01-01'
export const MAX_LOG_STEPS=1000000

export function localToday(now=new Date()) {
  const pad=n=>String(n).padStart(2,'0')
  return `${now.getFullYear()}-${pad(now.getMonth()+1)}-${pad(now.getDate())}`
}

export function validCalendarDate(value) {
  if(typeof value!=='string'||!/^\d{4}-\d{2}-\d{2}$/.test(value)) return false
  const parsed=new Date(`${value}T00:00:00Z`)
  return Number.isFinite(parsed.getTime()) && parsed.toISOString().slice(0,10)===value
}

export function validEntry(row) {
  return !!row && validCalendarDate(row.date) && row.date>=MIN_LOG_DATE &&
    Number.isInteger(row.daily_steps) && row.daily_steps>=0 && row.daily_steps<=MAX_LOG_STEPS &&
    ['sleep_score','stress_score'].every(k=>Number.isFinite(row[k])&&row[k]>=0&&row[k]<=100)
}

export function validateLog(data) {
  if (data?.source!=='local'||!Array.isArray(data.observations)||
      !data.observations.every(validEntry)||
      !data.observations.every((r,i,a)=>i===0||r.date>a[i-1].date)) throw new Error('Unexpected daily log response')
  return data
}

export function blankEntry(today=localToday()) {
  return {date:today,daily_steps:'',sleep_score:'',stress_score:''}
}

export function entryToForm(row) {
  return {date:row.date,daily_steps:String(row.daily_steps),sleep_score:String(row.sleep_score),stress_score:String(row.stress_score)}
}

export function parseEntry(form,today=localToday()) {
  if(!validCalendarDate(form.date)||form.date<MIN_LOG_DATE||form.date>today) throw new Error('Choose a valid date between 1900 and today.')
  if(['daily_steps','sleep_score','stress_score'].some(k=>typeof form[k]!=='string'||form[k].trim()==='')) throw new Error('Enter all three measurements.')
  const row={date:form.date,daily_steps:Number(form.daily_steps),sleep_score:Number(form.sleep_score),stress_score:Number(form.stress_score)}
  if(!Number.isInteger(row.daily_steps)||row.daily_steps<0||row.daily_steps>MAX_LOG_STEPS) throw new Error('Steps must be a whole number from 0 to 1,000,000.')
  if(!['sleep_score','stress_score'].every(k=>Number.isFinite(row[k])&&row[k]>=0&&row[k]<=100)) throw new Error('Sleep and stress scores must be between 0 and 100.')
  return row
}

export function mutationError(error) {
  if(error.status===409) return 'That date already has a measurement. Edit the existing entry or choose another date.'
  if(error.status===404) return 'This entry no longer exists. Reload the log to see the current records.'
  if(error.status===422) return 'The API rejected the measurement. Check the date and values.'
  return 'The request could not be confirmed. Reload the log before trying again to check whether the change was saved.'
}
