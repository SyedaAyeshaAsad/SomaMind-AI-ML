"""Verify frozen working-tree bytes. Optional repair ONLY exact original line endings.
No model loading, training, scoring, or changes to freeze/metadata values.
"""
import argparse
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = Path(__file__).with_name('frozen_checkout_manifest.json')

def digest(data):
    return hashlib.sha256(data).hexdigest()

def verify(root, manifest, restore=False):
    corrections = []
    errors = []
    for name, spec in manifest.items():
        path = root / name
        try:
            raw = path.read_bytes()
        except OSError:
            errors.append(f'Missing: {name}')
            continue
        if digest(raw) == spec['sha256']:
            continue
        if spec['eol'] in ('lf', 'crlf'):
            normalized = raw.replace(b'\r\n', b'\n')
            if spec['eol'] == 'crlf':
                normalized = normalized.replace(b'\n', b'\r\n')
            if digest(normalized) == spec['sha256']:
                corrections.append((path, normalized, name))
                continue
        errors.append(f'Content mismatch (not line endings): {name}')
    for error in errors:
        print(error)
    for _, _, name in corrections:
        print(f'Exact original line endings recoverable: {name}')
    if errors:
        print('BLOCKED: no repairs written. Restore original files from the verified backup.')
        return 1
    if corrections and not restore:
        print('BLOCKED: checkout line endings differ. Use --restore-line-endings only after backup.')
        return 1
    if restore:
        for path, data, name in corrections:
            path.write_bytes(data)
            print(f'Restored original bytes: {name}')
        # Re-read every file after the intentional restoration.
        return verify(root, manifest)
    print(f'PASS: {len(manifest)} original fingerprints match. No ML scoring or training.')
    return 0

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--restore-line-endings', action='store_true')
    args = parser.parse_args()
    return verify(ROOT, json.loads(MANIFEST.read_text(encoding='utf-8')), args.restore_line_endings)

if __name__ == '__main__':
    sys.exit(main())
