import test from 'node:test';
import assert from 'node:assert/strict';
import worker, { selectRange } from './download-worker.mjs';

const data = new TextEncoder().encode('0123456789');
const env = { FILES: {
  head: async () => ({size: data.length, httpEtag: '"version-1"', uploaded: new Date('2026-12-02T12:00:00Z')}),
  get: async (_, options) => ({body: options?.range ? data.slice(options.range.offset, options.range.offset + options.range.length) : data})
}};
const req = (headers, method = 'GET') => new Request('https://example.com/yoga/Yoga-v0.4.zip', {method, headers});
test('resume ranges and suffixes have exact offsets', () => {
  assert.deepEqual(selectRange('bytes=3-', 10), {offset: 3, length: 7});
  assert.deepEqual(selectRange('bytes=-3', 10), {offset: 7, length: 3});
  assert.deepEqual(selectRange('bytes=2-99', 10), {offset: 2, length: 8});
  assert.equal(selectRange('bytes=10-', 10), false);
  assert.equal(selectRange('bytes=-0', 10), false);
});
test('partial response returns exactly the requested bytes', async () => {
  const r = await worker.fetch(req({Range:'bytes=3-6'}), env);
  assert.equal(r.status, 206); assert.equal(await r.text(), '3456');
  assert.equal(r.headers.get('Content-Range'), 'bytes 3-6/10');
  assert.equal(r.headers.get('Content-Length'), '4');
});
test('stale If-Range returns the complete current file', async () => {
  const r = await worker.fetch(req({Range:'bytes=3-', 'If-Range':'"old"'}), env);
  assert.equal(r.status, 200); assert.equal(await r.text(), '0123456789');
});
test('matching If-Range resumes and bad offsets return 416', async () => {
  assert.equal((await worker.fetch(req({Range:'bytes=3-', 'If-Range':'"version-1"'}), env)).status, 206);
  const r = await worker.fetch(req({Range:'bytes=100-'}), env);
  assert.equal(r.status, 416); assert.equal(r.headers.get('Content-Range'), 'bytes */10');
});
test('conditional GET and HEAD preserve validators', async () => {
  assert.equal((await worker.fetch(req({'If-None-Match':'"version-1"'}), env)).status, 304);
  const r = await worker.fetch(req({Range:'bytes=1-2'}, 'HEAD'), env);
  assert.equal(r.status, 200); assert.equal(r.headers.get('Content-Length'), '10'); assert.equal(await r.text(), '');
});
test('public entry downloads without authentication', async () => {
  const r = await worker.fetch(new Request('https://example.com/yoga'), env);
  assert.equal(r.status, 302); assert.equal(r.headers.get('Location'), '/yoga/Yoga-v0.4.zip');
});
test('unknown paths and write requests are rejected', async () => {
  assert.equal((await worker.fetch(new Request('https://example.com/yoga-admin'), env)).status, 404);
  assert.equal((await worker.fetch(req({}, 'PUT'), env)).status, 405);
});
