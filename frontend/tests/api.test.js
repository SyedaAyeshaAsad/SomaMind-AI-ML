import {test} from 'node:test'
import assert from 'node:assert/strict'
import {apiUrl, getHealth} from '../src/services/api.js'

const good = { status: 'ok', service: 'somamind-project2', api_version: '1', model_status: 'not_checked' }
test('namespaced endpoint supports proxy and configured base', () => {
  assert.equal(apiUrl('/health', ''), '/api/project2/health')
  assert.equal(apiUrl('/health','http://127.0.0.1:8001/'), 'http://127.0.0.1:8001/api/project2/health')
  assert.throws(() => apiUrl('//other.example', ''))
})
test('successful health check validates service identity', async () => {
  let requested
  const actual = await getHealth({base:'', fetchImpl: async (url, opts) => { requested = [url, opts.method]; return new Response(JSON.stringify(good)) }})
  assert.deepEqual(requested, ['/api/project2/health', 'GET']); assert.deepEqual(actual, good)
})
test('rejects wrong service', async () => {
  await assert.rejects(getHealth({fetchImpl:async () => new Response(JSON.stringify({...good, service:'project1'}))}), /Unexpected/)
})
test('rejects HTTP failure', async () => {
  await assert.rejects(getHealth({fetchImpl:async () => new Response('', {status:503})}), /503/)
})
test('rejects unavailable connection', async () => {
  await assert.rejects(getHealth({fetchImpl:async () => { throw new Error('offline') }}), /offline/)
})
test('aborts timed-out request', async () => {
  await assert.rejects(getHealth({timeoutMs: 5, fetchImpl: async (_url, {signal}) => new Promise((resolve,reject) => signal.addEventListener('abort', () => reject(new Error('aborted')), {once:true}))}), /aborted/)
})
