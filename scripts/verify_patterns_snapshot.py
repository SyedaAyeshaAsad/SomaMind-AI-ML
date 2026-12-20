"""Verify the bundled UI snapshot against the original frozen metadata, read-only.

Run from repository root: python -m scripts.verify_patterns_snapshot
"""
import argparse
from pathlib import Path
from backend.app.services.patterns import SNAPSHOT, export_snapshot, load_patterns


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--metadata', type=Path, default=Path('models/model_metadata.json'))
    parser.add_argument('--freeze', type=Path, default=Path('reports/final_evaluation/evaluation_freeze.json'))
    args = parser.parse_args()
    expected = export_snapshot(args.metadata.read_bytes(), args.freeze.read_bytes())
    if expected != SNAPSHOT.read_bytes():
        raise SystemExit('Snapshot does not match frozen metadata')
    load_patterns()
    print('Verified: frozen development aggregate snapshot; no models loaded or scored.')


if __name__ == '__main__':
    main()
