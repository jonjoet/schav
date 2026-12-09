/** Range-capable local test server, adapted from cc_gcev ff07be6 (MIT). */
import { createReadStream, existsSync, statSync } from 'node:fs';
import { createServer } from 'node:http';
import { extname, resolve, sep } from 'node:path';
export async function serve(roots) {
  const mime = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json',
    '.css': 'text/css', '.wasm': 'application/wasm', '.svg': 'image/svg+xml', '.png': 'image/png' };
  const server = createServer((req, res) => {
    try {
      const pathname = decodeURIComponent(new URL(req.url, 'http://localhost').pathname);
      const match = Object.entries(roots).find(([prefix]) => pathname.startsWith(prefix));
      if (!match) { res.writeHead(404); res.end(); return; }
      const [prefix, root] = match, path = resolve(root, pathname.slice(prefix.length) || 'index.html');
      if (!path.startsWith(resolve(root) + sep) || !existsSync(path) || !statSync(path).isFile()) {
        res.writeHead(404); res.end(); return;
      }
      const { size } = statSync(path);
      res.setHeader('Content-Type', mime[extname(path)] || 'application/octet-stream');
      res.setHeader('Accept-Ranges', 'bytes');
      if (req.headers.range && size) {
        const [, a, b] = /^bytes=(\d+)-(\d*)$/.exec(req.headers.range) || [];
        const start = Number(a), end = b ? Math.min(Number(b), size - 1) : size - 1;
        if (!Number.isInteger(start) || start > end) { res.writeHead(416); res.end(); return; }
        res.writeHead(206, { 'Content-Range': `bytes ${start}-${end}/${size}`, 'Content-Length': end - start + 1 });
        createReadStream(path, { start, end }).pipe(res);
      } else {
        res.writeHead(200, { 'Content-Length': size });
        createReadStream(path).pipe(res);
      }
    } catch (error) { res.writeHead(500); res.end(String(error)); }
  });
  await new Promise(done => server.listen(0, '127.0.0.1', done));
  return { url: `http://127.0.0.1:${server.address().port}`, close: () => new Promise(done => server.close(done)) };
}
