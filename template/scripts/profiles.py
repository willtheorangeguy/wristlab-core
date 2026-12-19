"""Provision installed watch compiler data as encrypted GitHub Actions secrets."""
import base64
import io
import json
from pathlib import Path
import subprocess
import sys
import tarfile


def parts(base):
    data = io.BytesIO()
    with tarfile.open(fileobj=data, mode='w:xz', preset=9) as archive:
        for device in json.loads(Path(__file__).with_name('devices.json').read_text(encoding='utf-8')):
            for name in ('compiler.json', device + '.bin'):
                relative = Path('Devices') / device / name
                archive.add(base / relative, arcname=relative.as_posix())
    encoded = base64.b64encode(data.getvalue())
    return [encoded[i:i+46000] for i in range(0, len(encoded), 46000)]


def provision(base, repo):
    chunks = parts(base)
    if len(chunks) > 20:
        raise ValueError('Increase the profile chunk count in release.yml first')
    for index, part in enumerate(chunks, 1):
        subprocess.run(['gh', 'secret', 'set', f'WATCH_DATA_{index}', '-R', repo],
                       input=part, check=True)
    subprocess.run(['gh', 'secret', 'set', 'WATCH_DATA_COUNT', '-R', repo],
                   input=str(len(chunks)).encode(), check=True)


if __name__ == '__main__':
    provision(Path(sys.argv[1]), sys.argv[2])
