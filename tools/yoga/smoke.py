#!/usr/bin/env python3
"""Exercise the extracted release with the same options as Start AI.cmd."""
import argparse
import hashlib
import gzip
import json
import pathlib
import os
import subprocess
import time
import urllib.request


def request(path, body=None):
    data = None if body is None else json.dumps(body).encode()
    headers = {'Accept-Encoding': 'gzip'}
    if body is not None:
        headers['Content-Type'] = 'application/json'
    req = urllib.request.Request('http://127.0.0.1:18080' + path, data=data, headers=headers)
    with urllib.request.urlopen(req, timeout=180) as res:
        data = res.read()
        return gzip.decompress(data) if res.headers.get('Content-Encoding') == 'gzip' else data


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('folder', type=pathlib.Path)
    ap.add_argument('--server', type=pathlib.Path)
    ap.add_argument('--report', type=pathlib.Path, default=pathlib.Path('smoke-report.json'))
    ap.add_argument('--log', type=pathlib.Path, default=pathlib.Path('yoga-server-test.log'))
    ap.add_argument('--quick', action='store_true')
    args = ap.parse_args()
    root = args.folder.resolve()
    server = args.server.resolve() if args.server else root / 'runtime' / 'yoga-server.exe'
    files = 0
    for line in (root / 'SHA256SUMS.txt').read_text().splitlines():
        digest, name = line.split('  ', 1)
        h = hashlib.sha256()
        with (root / name).open('rb') as f:
            for block in iter(lambda: f.read(1024 * 1024), b''):
                h.update(block)
        assert h.hexdigest() == digest, 'Hash mismatch: ' + name
        files += 1
    model = next((root / 'models').glob('*.gguf'))
    config = json.loads((root / 'ui-defaults.json').read_text())
    cmd = [str(server), '--model', str(model), '--host', '127.0.0.1', '--port', '18080',
           '--ctx-size', '4096', '--parallel', '1', '--n-gpu-layers', '0', '--offline',
           '--ui-config-file', str(root / 'ui-defaults.json'), '--alias', 'Yoga', '--threads', '4']
    report = {'verified_files': files, 'command': cmd, 'answers': []}
    with args.log.open('w') as log:
        proc = subprocess.Popen(cmd, cwd=root, stdout=log, stderr=subprocess.STDOUT)
        start = time.monotonic()
        try:
            while True:
                if proc.poll() is not None:
                    raise RuntimeError('Server exited: see yoga-server-test.log')
                try:
                    health = json.loads(request('/health'))
                    if health['status'] == 'ok':
                        break
                except (OSError, ValueError):
                    pass
                if time.monotonic() - start > 180:
                    raise TimeoutError('Server did not become ready')
                time.sleep(0.5)
            report['load_seconds'] = round(time.monotonic() - start, 3)
            html = request('/').decode('utf-8')
            assert '<html' in html.lower() or '<!doctype' in html.lower(), 'Missing embedded UI'
            props = json.loads(request('/props'))
            assert props['ui_settings']['systemMessage'] == config['systemMessage'], 'C++ defaults not loaded'
            report['embedded_ui_bytes'] = len(html)
            ref = next(p for p in (root / 'reference').rglob('index.html') if p.parent.name == 'en')
            assert ref.stat().st_size > 1000
            report['reference_index'] = str(ref.relative_to(root))
            questions = [
                'In C++17, why can push_back invalidate a pointer into std::vector? Answer in three sentences.',
                'Write a complete C++17 program using std::optional<int> and std::nullopt. Include main with assert tests for both cases. Output only one cpp code block.',
                'In C++17, is deleting a derived object through a base pointer safe if the base has no virtual destructor? Explain briefly.'
            ]
            if args.quick:
                questions = ['Reply with only the word READY.']
            for q in questions:
                t = time.monotonic()
                answer = json.loads(request('/v1/chat/completions', {
                    'model': 'Yoga', 'messages': [{'role': 'system', 'content': config['systemMessage']},
                                                  {'role': 'user', 'content': q}],
                    'max_tokens': 16 if args.quick else 384, 'temperature': 0, 'seed': 42, 'stream': False}))
                content = answer['choices'][0]['message']['content']
                assert len(content.strip()) > (1 if args.quick else 30), 'Empty model response'
                report['answers'].append({'question': q, 'content': content,
                    'seconds': round(time.monotonic() - t, 3), 'usage': answer.get('usage'), 'timings': answer.get('timings')})
                args.report.write_text(json.dumps(report, indent=2) + '\n')
            report['status'] = 'passed'
            args.report.write_text(json.dumps(report, indent=2) + '\n')
            print(json.dumps({'status': 'passed', 'verified_files': files,
                              'load_seconds': report['load_seconds'], 'answers': len(report['answers'])}))
        finally:
            if os.name == 'nt':
                subprocess.run(['taskkill', '/PID', str(proc.pid), '/T', '/F'], stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT)
            else:
                proc.terminate()
            try:
                proc.wait(timeout=15)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()


if __name__ == '__main__':
    main()
