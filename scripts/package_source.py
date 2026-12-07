"""Package owned source and verify the extracted project without local media/weights."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT/'output/Source_Release_20261207')
    parser.add_argument('--verify', action='store_true', help='Run unit tests in the extracted source-only project')
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    files = set()
    for folder in ('traffic_violation', 'configs', 'scripts', 'tests', 'docs', 'notebooks', 'team'):
        files.update(p for p in (ROOT/folder).rglob('*') if p.is_file()
                     and '__pycache__' not in p.parts and p.suffix not in {'.pyc', '.log'})
    for name in ('README.md', 'AGENTS.md', 'pyproject.toml', 'requirements-windows.lock.txt',
                 'Start-TrafficLab.cmd', '.env.example', '.gitignore', '.gitattributes', 'Dockerfile', '.dockerignore',
                 'models/README.md', 'data/sources.example.csv', 'data/real-pilots/manifest.json',
                 'output/Defense_Completion_20261201/README.md'):
        path = ROOT/name
        if path.is_file():
            files.add(path)
    files.update((ROOT/'models').glob('*.source.json'))
    for event_dir in ('data/event-test', 'data/event-test-v2'):
        if (ROOT/event_dir).is_dir():
            files.update(p for p in (ROOT/event_dir).rglob('*') if p.is_file() and p.suffix in {'.json', '.md'})
    for review_dir in (ROOT/'data').glob('event-review-*'):
        if review_dir.is_dir():
            files.update(p for p in review_dir.glob('*.json') if p.is_file())
    files.update((ROOT/'output').glob('H02.DTC235200800*.docx'))
    # Tests verify parity with the published current notebook, not only notebooks/.
    current_notebook = ROOT/'output/H02_Colab_801010_v2.ipynb'
    if current_notebook.is_file():
        files.add(current_notebook)
    files.update((ROOT/'output/Defense_Pair_20261130').glob('*.json'))
    files.update((ROOT/'output/Defense_Completion_20261201').glob('*.json'))
    if (ROOT/'output/Event_Test_v2_20261207').is_dir():
        files.update((ROOT/'output/Event_Test_v2_20261207').glob('*.json'))
    stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    target = args.output/f'traffic-lab-source-{stamp}.zip'
    inventory = {}
    with zipfile.ZipFile(target, 'x', zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(files):
            relative = path.relative_to(ROOT).as_posix()
            content = path.read_bytes()
            inventory[relative] = dict(bytes=len(content), sha256=hashlib.sha256(content).hexdigest())
            archive.writestr(relative, content)
        archive.writestr('SOURCE_INVENTORY.json', json.dumps(inventory, ensure_ascii=False, indent=2))
    report = dict(file=str(target), sha256=hashlib.sha256(target.read_bytes()).hexdigest(),
                  bytes=target.stat().st_size, source_files=len(inventory),
                  includes_media_or_weights=False, verification='not_requested')
    with zipfile.ZipFile(target) as archive:
        if archive.testzip() is not None:
            raise ValueError('ZIP CRC verification failed')
        report['crc_valid'] = True
        if args.verify:
            with tempfile.TemporaryDirectory(prefix='h02-source-review-') as temp:
                stage = Path(temp)/'project'
                archive.extractall(stage)
                for name, meta in inventory.items():
                    if hashlib.sha256((stage/name).read_bytes()).hexdigest() != meta['sha256']:
                        raise ValueError('Extracted hash mismatch: '+name)
                env = dict(os.environ, PYTHONUTF8='1', PYTHONPATH=str(stage))
                for key in ('TRAFFIC_DATA_DIR', 'TRAFFIC_MODELS_DIR', 'TRAFFIC_CONFIG_PATH'):
                    env.pop(key, None)
                probe = subprocess.run([sys.executable, '-c', 'import traffic_violation; print(traffic_violation.__file__)'],
                                       cwd=stage, env=env, capture_output=True, text=True, encoding='utf8', check=True)
                if not Path(probe.stdout.strip()).resolve().is_relative_to(stage.resolve()):
                    raise ValueError('Isolation check imported the original workspace')
                log = args.output/'extracted-tests.log'
                with log.open('w', encoding='utf8') as stream:
                    result = subprocess.run([sys.executable, '-m', 'unittest', 'discover', '-s', 'tests', '-v'],
                                            cwd=stage, env=env, stdout=stream, stderr=subprocess.STDOUT)
                report.update(verification='passed' if result.returncode == 0 else 'failed',
                              test_log=str(log), extracted_source_import_verified=True,
                              extracted_hashes_verified=True, test_exit_code=result.returncode)
    (args.output/'receipt.json').write_text(json.dumps(report, indent=2), encoding='utf8')
    print(json.dumps(report), flush=True)
    return 0 if report['verification'] != 'failed' else 1


if __name__ == '__main__':
    raise SystemExit(main())
