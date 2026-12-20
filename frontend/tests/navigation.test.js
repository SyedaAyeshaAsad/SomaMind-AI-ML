import { test } from 'node:test'
import assert from 'node:assert/strict'
import {PAGES, pageHref, pageFromHash} from '../src/navigation.js'

test('all four pages round trip and are unique', () => {
  assert.equal(PAGES.length, 4)
  assert.equal(new Set(PAGES.map(p => p.id)).size, 4)
  for (const p of PAGES) assert.equal(pageFromHash(pageHref(p.id)), p.id)
})
test('empty and invalid paths safely return overview', () => {
  for (const x of ['', undefined, '#/missing', '#__proto__', '#/constructor']) assert.equal(pageFromHash(x), 'overview')
})
