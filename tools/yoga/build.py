#!/usr/bin/env python3
"""Build Yoga's portable Windows ZIP on an online personal machine."""
import argparse
import hashlib
import json
import pathlib
import re
import shutil
import subprocess
import sys
import zipfile

BASE = pathlib.Path(__file__).resolve().parent
MODEL = 'qwen2.5-coder-1.5b-instruct-q4_k_m.gguf'
REV = 'f86cb2c1fa58255f8052cc32aeede1b7482d4361'
REFERENCE_POLICY = "default-src 'self' file: data: blob:; script-src 'self' file: 'unsafe-inline'; style-src 'self' file: 'unsafe-inline'; connect-src 'none'; object-src 'none'; frame-src 'none'; form-action 'none'"
ASSETS = [
    (MODEL, f'https://huggingface.co/Qwen/Qwen2.5-Coder-1.5B-Instruct-GGUF/resolve/{REV}/{MODEL}',
     'cc324af070c2ecbfd324a30884d2f951a7ff756aba85cb811a6ec436933bb046'),
    ('html-book-20250209.zip', 'https://github.com/PeterFeicht/cppreference-doc/releases/download/v20250209/html-book-20250209.zip',
     '5389f2635f1417f05319b11f065ceecd1a8442c9143e2c127409137396b0c81c'),
    ('Qwen-LICENSE.txt', f'https://huggingface.co/Qwen/Qwen2.5-Coder-1.5B-Instruct-GGUF/resolve/{REV}/LICENSE',
     '832dd9e00a68dd83b3c3fb9f5588dad7dcf337a0db50f7d9483f310cd292e92e'),
]


def sha(path):
    h = hashlib.sha256()
    with pathlib.Path(path).open('rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def extract(path, destination):
    destination = pathlib.Path(destination)
    destination.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path) as z:
        for item in z.infolist():
            name = item.filename.replace('\\', '/')
            if ':' in name or name.startswith('/') or '..' in pathlib.PurePosixPath(name).parts:
                raise ValueError('Unsafe archive path: ' + item.filename)
            if (item.external_attr >> 16) & 0o170000 == 0o120000:
                raise ValueError('Archive symlink rejected: ' + item.filename)
        z.extractall(destination)


def download(asset, cache):
    name, url, digest = asset
    target = cache / name
    if target.exists() and sha(target) == digest:
        return target
    partial = target.with_name(name + '.part')
    print('Downloading ' + name, flush=True)
    subprocess.run(['curl', '--fail', '--location', '--retry', '3', '--connect-timeout', '30',
                    '--max-time', '1800', '--continue-at', '-', '--output', str(partial), url], check=True)
    if sha(partial) != digest:
        partial.unlink()
        raise ValueError('SHA-256 mismatch: ' + name)
    partial.replace(target)
    return target


def sanitize_reference(folder):
    """Keep the reference local even if the destination PC later gets Internet."""
    scripts = re.compile(r'<script\b[^>]*>[\s\S]*?</script\s*>', re.IGNORECASE)
    tracking = re.compile(r'googletagmanager\.com|google-analytics\.com|\bgtag\s*\(|GoogleAnalyticsObject|window\.dataLayer', re.IGNORECASE)
    marker = '<meta http-equiv="Content-Security-Policy" content="' + REFERENCE_POLICY + '">'
    removed = 0
    for path in pathlib.Path(folder).rglob('*.html'):
        text = path.read_text(encoding='utf-8')
        def strip(match):
            nonlocal removed
            if tracking.search(match.group(0)):
                removed += 1
                return ''
            return match.group(0)
        text = scripts.sub(strip, text)
        if marker not in text:
            text, count = re.subn(r'(<head\b[^>]*>)', lambda m: m.group(1) + '\n' + marker, text, count=1, flags=re.IGNORECASE)
            if not count:
                raise ValueError('Reference HTML has no head: ' + str(path))
        path.write_text(text, encoding='utf-8')
    # The upstream offline book omits the live wiki/jQuery dependency loaders.
    # Its optional helper files must not assume those website libraries exist.
    for name, dependency in [('skin_scripts.js', 'mw'), ('site_scripts.js', 'jQuery')]:
        for path in pathlib.Path(folder).rglob(name):
            text = path.read_text(encoding='utf-8')
            marker = '/* Yoga offline dependency guard */'
            if marker not in text:
                path.write_text(marker + '\nif (window.' + dependency + ') {\n' + text + '\n}\n', encoding='utf-8')
    return removed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--runtime', type=pathlib.Path, required=True, help='Verified static Windows runtime ZIP')
    parser.add_argument('--cache', type=pathlib.Path, default=BASE / 'downloads')
    parser.add_argument('--output', type=pathlib.Path, default=BASE / 'dist')
    args = parser.parse_args()
    args.cache.mkdir(parents=True, exist_ok=True)
    lock = json.loads((BASE / 'runtime-lock.json').read_text())
    if sha(args.runtime) != lock['sha256']:
        raise ValueError('Static runtime SHA-256 mismatch')
    stage = args.output / 'Yoga'
    archive = args.output / 'Yoga.zip'
    if stage.exists() or archive.exists():
        raise ValueError('Output already exists; choose a new --output directory')
    inputs = [download(a, args.cache) for a in ASSETS]
    stage.mkdir(parents=True)
    extract(args.runtime, stage / 'runtime')
    if not (stage / 'runtime' / 'yoga-server.exe').is_file():
        raise ValueError('Missing static llama-server.exe')
    (stage / 'models').mkdir()
    shutil.copyfile(inputs[0], stage / 'models' / MODEL)
    extract(inputs[1], stage / 'reference')
    removed_tracking_scripts = sanitize_reference(stage / 'reference')
    indices = [p for p in (stage / 'reference').rglob('index.html') if p.parent.name == 'en']
    if len(indices) != 1:
        raise ValueError('Cannot locate English reference index')
    for name in ['README.txt', 'Start AI.cmd', 'Open Yoga.url', 'C++ assistant prompt.txt',
                 'ui-defaults.json', 'THIRD-PARTY-NOTICES.txt', 'Verify files.ps1',
                 'Yoga-LICENSE.txt', 'Reference-CC-BY-SA-3.0.txt', 'Reference-GFDL-1.2.txt']:
        shutil.copyfile(BASE / name, stage / name)
    shutil.copyfile(inputs[2], stage / 'Qwen-LICENSE.txt')
    rel = str(indices[0].relative_to(stage)).replace('/', '\\')
    (stage / 'C++ Reference.cmd').write_bytes(('@echo off\r\nstart "" "%~dp0' + rel + '"\r\n').encode('ascii'))
    provenance = {'version': '0.5', 'model_revision': REV, 'runtime': lock,
                  'removed_reference_tracking_scripts': removed_tracking_scripts,
                  'inputs': [{'name': a[0], 'url': a[1], 'sha256': a[2]} for a in ASSETS]}
    (stage / 'BUILD.json').write_text(json.dumps(provenance, indent=2) + '\n', encoding='utf-8')
    manifest = ''.join(f'{sha(p)}  {p.relative_to(stage).as_posix()}\n' for p in sorted(stage.rglob('*')) if p.is_file())
    (stage / 'SHA256SUMS.txt').write_text(manifest, encoding='utf-8')
    partial = archive.with_suffix('.zip.part')
    with zipfile.ZipFile(partial, 'w', allowZip64=True) as z:
        for p in sorted(stage.rglob('*')):
            if not p.is_file():
                continue
            info = zipfile.ZipInfo(p.relative_to(args.output).as_posix(), date_time=(2026, 12, 2, 0, 0, 0))
            info.external_attr = 0o100644 << 16
            info.compress_type = zipfile.ZIP_STORED if p.suffix == '.gguf' else zipfile.ZIP_DEFLATED
            with p.open('rb') as src, z.open(info, 'w', force_zip64=True) as dst:
                shutil.copyfileobj(src, dst, 1024 * 1024)
    with zipfile.ZipFile(partial) as z:
        if z.testzip():
            raise ValueError('ZIP integrity failure')
    partial.replace(archive)
    digest = sha(archive)
    archive.with_suffix('.zip.sha256').write_text(digest + '  Yoga.zip\n', encoding='ascii')
    print(json.dumps({'archive': str(archive.resolve()), 'bytes': archive.stat().st_size, 'sha256': digest}), flush=True)


if __name__ == '__main__':
    try:
        main()
    except Exception as exc:
        sys.exit(str(exc))
