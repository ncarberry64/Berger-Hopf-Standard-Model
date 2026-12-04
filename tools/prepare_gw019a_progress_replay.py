"""Verify the reviewed GW019A snapshot and prepare a separate, writable replay.

No network request is made unless a --download group is explicitly selected.
Existing files are never replaced if they differ from their recorded checksum.
The scientific snapshot in artifacts is never used as a runtime output folder.
"""
from pathlib import Path
import argparse
import hashlib
import json
import shutil
import urllib.request

REPO = Path(__file__).resolve().parents[1]
PACKET = REPO / 'artifacts/lensing/gw019a_20261204'


def sha256(path):
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(8 * 1024**2), b''):
            digest.update(block)
    return digest.hexdigest()


def contained(root, relative):
    result = (root / relative).resolve()
    if not result.is_relative_to(root.resolve()):
        raise ValueError(f'Path escapes destination: {relative}')
    return result


def verify():
    manifest = json.loads((PACKET / 'PACKET_MANIFEST.json').read_text())
    for entry in manifest['files']:
        path = contained(PACKET, entry['path'])
        if path.stat().st_size != entry['bytes'] or sha256(path) != entry['sha256']:
            raise ValueError(f'Snapshot checksum mismatch: {entry["path"]}')
    return manifest


def copy_exact(source, target):
    if target.exists():
        if sha256(target) != sha256(source):
            raise FileExistsError(f'Preserving differing existing replay file: {target}')
        return
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target)


def materialize(destination, manifest):
    # Keep original relative layout, because the reviewed modules use that layout.
    # Do not copy stream completion receipts: no native chunks exist in a new replay.
    inputs = {'STACEY2020_TABLE1.json', 'CATALOG_COMPARISON.json', 'PROTOCOL.json',
              'NOISE_AUDIT.json', 'SKY_SOURCE_RECEIPT.json',
              'RESOLVED_BRANCH_DIAGNOSTIC.json'}
    count = 0
    for entry in manifest['files']:
        relative = entry['source_relative_path']
        path = Path(relative)
        if ('superseded' in entry['classification'] or
            not (path.suffix == '.py' or path.name in inputs or
                 path.name.endswith('.receipt.json') or
                 relative.endswith('aips2025_source/RECEIPT.json'))):
            continue
        copy_exact(PACKET / entry['path'], contained(destination, relative))
        count += 1
    return count


def write_chunks_list(destination):
    root = destination / 'gw019a_finechannel_20261204'
    manifest_path = root / 'calibration_import/STREAM_MANIFEST_V2.json'
    stream = json.loads(manifest_path.read_text())
    if stream.get('complete_18_idi') is not True or len(stream['files']) != 18:
        raise ValueError('Native reconstruction must complete all 18 IDI files first')
    chunks = [chunk for record in stream['files'] for chunk in record['chunks']]
    if len(chunks) != stream['total_chunks']:
        raise ValueError('Native manifest chunk count is inconsistent')
    paths = []
    for chunk in chunks:
        path = Path(chunk['path'])
        path = path.resolve() if path.is_absolute() else contained(destination, path)
        if not path.is_relative_to(destination.resolve()):
            raise ValueError(f'Native chunk belongs to another replay: {path}')
        if not path.is_file() or path.stat().st_size != chunk['bytes']:
            raise ValueError(f'Missing or wrong-size native chunk: {path}')
        paths.append(str(path))
    output = root / 'extended/REPLAY_CHUNKS.json'
    rendered = (json.dumps(paths, indent=2) + '\n').encode('utf-8')
    if output.exists() and output.read_bytes() != rendered:
        raise FileExistsError(f'Preserving a different existing chunks list: {output}')
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(rendered)
    print(f'Wrote {len(paths)} verified-present chunk paths to {output}.')


def download_one(destination, entry):
    target = contained(destination, entry['path'])
    if target.exists():
        if target.stat().st_size == entry['bytes'] and sha256(target) == entry['sha256']:
            print(f'Verified existing {entry["path"]}', flush=True)
            return
        raise FileExistsError(f'Preserving existing file with a different checksum: {target}')
    target.parent.mkdir(parents=True, exist_ok=True)
    part = target.with_name(target.name + '.download-part')
    if part.exists():
        raise FileExistsError(f'Preserving unfinished download: {part}')
    print(f'Downloading {entry["path"]} ({entry["bytes"]} bytes)', flush=True)
    request = urllib.request.Request(entry['url'], headers={'User-Agent': 'BHSM-GW019A-replay'})
    with urllib.request.urlopen(request, timeout=60) as source, part.open('xb') as output:
        shutil.copyfileobj(source, output, 8 * 1024**2)
    if part.stat().st_size != entry['bytes'] or sha256(part) != entry['sha256']:
        raise ValueError(f'Download failed recorded size/SHA256 check; retained {part}')
    part.rename(target)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--destination', type=Path, help='Separate writable replay directory, e.g. tmp/gw019a_replay')
    parser.add_argument('--download', action='append', choices=['calibration', 'raw'], default=[])
    parser.add_argument('--write-chunks-list', action='store_true', help='Build REPLAY_CHUNKS.json after a complete native reconstruction')
    args = parser.parse_args()
    manifest = verify()
    print(f'Verified {len(manifest["files"])} snapshot files ({manifest["total_bytes"]} bytes).')
    if (args.download or args.write_chunks_list) and args.destination is None:
        parser.error('--download and --write-chunks-list require --destination')
    if args.destination is None:
        return
    destination = args.destination.resolve()
    if destination == PACKET or destination.is_relative_to(PACKET):
        parser.error('Runtime destination must be outside the retained packet')
    if args.write_chunks_list:
        write_chunks_list(destination)
        if not args.download:
            return
    print(f'Materialized {materialize(destination, manifest)} code/input files into {destination}.')
    if args.download:
        external = json.loads((PACKET / 'EXTERNAL_DATA.json').read_text())
        for entry in external['files']:
            if entry['group'] in args.download:
                download_one(destination, entry)


if __name__ == '__main__':
    main()
