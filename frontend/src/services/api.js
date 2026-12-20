import { validateAnalysis } from '../analysis.js'
import { validatePatterns } from "../patterns.js"
import { validEntry, validateLog } from '../dailyLog.js'

const defaultBase = import.meta.env?.VITE_PROJECT2_API_BASE || ''

export function apiUrl(path, base = defaultBase) {
  if (!path.startsWith('/') || path.startsWith('//')) throw new Error('Invalid API path')
  return `${String(base).replace(/\/+$/, '')}/api/project2${path}`
}

export async function requestJson(path, { fetchImpl = globalThis.fetch, base = defaultBase, signal, timeoutMs = 5000, method = 'GET', body } = {}) {
  const controller = new AbortController()
  const abort = () => controller.abort(signal?.reason)
  if (signal?.aborted) abort()
  else signal?.addEventListener('abort', abort, { once: true })
  const timer = setTimeout(() => controller.abort(), timeoutMs)
  try {
    const response = await fetchImpl(apiUrl(path, base), {
      method, headers: { Accept: 'application/json', ...(body === undefined ? {} : {'Content-Type':'application/json'}) },
      ...(body === undefined ? {} : {body:JSON.stringify(body)}), signal: controller.signal, cache:'no-store',
    })
    if (!response.ok) {
      const error = new Error(`API returned HTTP ${response.status}`)
      error.status=response.status
      throw error
    }
    if (response.status === 204) return null
    return await response.json()
  } finally {
    clearTimeout(timer)
    signal?.removeEventListener('abort', abort)
  }
}

export function getJson(path, options) { return requestJson(path, {...options,method:'GET',body:undefined}) }

export async function getHealth(options) {
  const result = await getJson('/health', options)
  if (result?.status !== 'ok' || result?.service !== 'somamind-project2' || result?.api_version !== '1') throw new Error('Unexpected Project 2 API response')
  return result
}

export async function getOverview(source, range, options) {
  const query = new URLSearchParams({ source, range })
  const result = await getJson(`/overview?${query}`, options)
  if (result?.source !== source || result?.range !== range || !Array.isArray(result.observations) ||
      !['ready', 'empty', 'not_connected'].includes(result.status) ||
      (result.status === 'ready' && (!result.current || !result.latest_date))) {
    throw new Error('Unexpected overview response')
  }
  return result
}

export async function getPatterns(options) {
  return validatePatterns(await getJson('/patterns', options))
}

export async function getDailyLog(options) {
  return validateLog(await getJson('/daily-log', options))
}

export async function createDailyEntry(entry, options) {
  const result=await requestJson('/daily-log',{...options,method:'POST',body:entry})
  if (!validEntry(result) || result.date!==entry.date) throw new Error('Unexpected saved entry')
  return result
}

export async function updateDailyEntry(originalDate, entry, options) {
  const result=await requestJson(`/daily-log/${encodeURIComponent(originalDate)}`,{...options,method:'PUT',body:entry})
  if (!validEntry(result) || result.date!==entry.date) throw new Error('Unexpected updated entry')
  return result
}

export async function deleteDailyEntry(targetDate, options) {
  const result=await requestJson(`/daily-log/${encodeURIComponent(targetDate)}`,{...options,method:'DELETE',body:undefined})
  if (result !== null) throw new Error('Unexpected delete response')
}

export async function getModelReadiness(options) {
  const result=await getJson('/model-readiness',options)
  if(!['not_checked','ready','unavailable'].includes(result?.status)||typeof result.message!=='string') throw new Error('Unexpected model readiness')
  return result
}

export async function analyzeDay(request, options) {
  const result=await requestJson('/analyze',{timeoutMs:120000,...options,method:'POST',body:request})
  return validateAnalysis(result,request)
}
