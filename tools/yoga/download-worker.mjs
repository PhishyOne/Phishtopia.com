const VERSION = '0.5';
const SHA256 = 'cac582399cc9d20e3acb068adea910c842008832e769e6797dc7047a8bd5b1d1';
const ARCHIVE = 'yoga-v0.5/Yoga.zip';

export function selectRange(header, size) {
  const m = /^bytes=(\d*)-(\d*)$/.exec(header || '');
  if (!m || (!m[1] && !m[2])) return null;
  let start, end;
  if (!m[1]) {
    const suffix = Number(m[2]);
    if (!Number.isSafeInteger(suffix) || suffix < 1) return false;
    start = Math.max(0, size - suffix);
    end = size - 1;
  } else {
    start = Number(m[1]);
    end = m[2] ? Math.min(Number(m[2]), size - 1) : size - 1;
  }
  if (!Number.isSafeInteger(start) || !Number.isSafeInteger(end) || start >= size || end < start) return false;
  return { offset: start, length: end - start + 1 };
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (!['GET', 'HEAD'].includes(request.method)) return new Response('Method not allowed', { status: 405, headers: { Allow: 'GET, HEAD' } });
    if (url.pathname === '/yoga' || url.pathname === '/yoga/') {
      return new Response(null, { status: 302, headers: { Location: '/yoga/Yoga-v0.5.zip', 'Cache-Control': 'no-store' } });
    }
    if (url.pathname === '/yoga/Yoga.zip.sha256') {
      return new Response(request.method === 'HEAD' ? null : SHA256 + '  Yoga.zip\n', { headers: { 'Content-Type': 'text/plain; charset=utf-8', 'Cache-Control': 'public, max-age=300' } });
    }
    if (url.pathname === '/yoga/release.json') {
      return Response.json({ name: 'Yoga', version: VERSION, platform: 'Windows x64', bytes: 1194054742, sha256: SHA256, download: '/yoga/Yoga-v0.5.zip' });
    }
    if (url.pathname !== '/yoga/Yoga-v0.5.zip') return new Response('Not found', { status: 404 });
    const meta = await env.FILES.head(ARCHIVE);
    if (!meta) return new Response('Release not ready', { status: 503, headers: { 'Retry-After': '60', 'Cache-Control': 'no-store' } });
    const headers = new Headers({
      'Content-Type': 'application/zip', 'Content-Disposition': 'attachment; filename="Yoga.zip"',
      'Accept-Ranges': 'bytes', ETag: meta.httpEtag, 'Last-Modified': meta.uploaded.toUTCString(),
      'Cache-Control': 'public, max-age=31536000, immutable', 'X-Content-Type-Options': 'nosniff',
      'X-Checksum-SHA256': SHA256
    });
    const noneMatch = request.headers.get('If-None-Match');
    const modifiedSince = request.headers.get('If-Modified-Since');
    const timestamp = Math.floor(meta.uploaded.getTime() / 1000) * 1000;
    if (noneMatch ? noneMatch.split(',').some(x => x.trim() === '*' || x.trim().replace(/^W\//, '') === meta.httpEtag)
      : modifiedSince && Date.parse(modifiedSince) >= timestamp) return new Response(null, { status: 304, headers });
    let range = null;
    if (request.method === 'GET') {
      const ifRange = request.headers.get('If-Range');
      if (!ifRange || ifRange === meta.httpEtag || Date.parse(ifRange) >= timestamp) range = selectRange(request.headers.get('Range'), meta.size);
    }
    if (range === false) {
      headers.set('Content-Range', `bytes */${meta.size}`);
      return new Response(null, { status: 416, headers });
    }
    headers.set('Content-Length', String(range ? range.length : meta.size));
    if (range) headers.set('Content-Range', `bytes ${range.offset}-${range.offset + range.length - 1}/${meta.size}`);
    if (request.method === 'HEAD') return new Response(null, { headers });
    const object = await env.FILES.get(ARCHIVE, range ? { range } : undefined);
    if (!object) return new Response('Not found', { status: 404 });
    return new Response(object.body, { status: range ? 206 : 200, headers });
  }
};
