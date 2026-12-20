const API_PREFIX = '/api/project1'
const CATEGORY_KEYS = new Set(['headache','neck_stiffness','shoulder_tension','back_discomfort','low_energy','general_fatigue'])
const PILLARS = ['move','reset','nourish']

async function request(path, {fetchImpl=globalThis.fetch, signal, method='GET', body, timeoutMs=15000}={}) {
  const controller = new AbortController()
  const abort = () => controller.abort(signal?.reason)
  if (signal?.aborted) abort()
  else signal?.addEventListener('abort',abort,{once:true})
  const timer = setTimeout(()=>controller.abort(),timeoutMs)
  try {
    const response = await fetchImpl(API_PREFIX+path,{
      method, headers:{Accept:'application/json',...(body===undefined?{}:{'Content-Type':'application/json'})},
      ...(body===undefined?{}:{body:JSON.stringify(body)}),signal:controller.signal,cache:'no-store'
    })
    if (!response.ok) throw new Error('Coach service unavailable')
    return await response.json()
  } finally {
    clearTimeout(timer)
    signal?.removeEventListener('abort',abort)
  }
}
export async function getCoachHealth(options) {
  const data = await request('/health',options)
  if(data?.status!=='healthy'||data.message!=='SomaMind AI API is running')throw new Error('Unexpected Wellness Coach health response')
  return data
}
export function validateCoachResponse(data) {
  if(data?.status==='needs_clarification' && typeof data.message==='string' && data.message.trim())return data
  if(data?.status!=='success'||!CATEGORY_KEYS.has(data.category)||
    !Number.isFinite(data.confidence)||data.confidence<0||data.confidence>1||typeof data.message!=='string'||
    !PILLARS.every(key=>Array.isArray(data.recommendations?.[key])&&data.recommendations[key].every(x=>typeof x==='string'&&x.trim()))) {
    throw new Error('Unexpected recommendation response')
  }
  return data
}
export async function getCoachSuggestions(description, options) {
  const text=description.trim()
  if(!text)throw new Error('Describe how you feel first.')
  return validateCoachResponse(await request('/predict',{...options,method:'POST',body:{text}}))
}
export function formatCategory(category) {
  return category.split('_').map(word=>word.charAt(0).toUpperCase()+word.slice(1)).join(' ')
}
