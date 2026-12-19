"""Provision only the two installed compiler profiles as encrypted Actions secrets."""
import base64
import io
from pathlib import Path
import subprocess
import sys
import tarfile

def provision(base, repo):
    data = io.BytesIO()
    with tarfile.open(fileobj=data, mode='w:xz') as archive:
        for device in ('fr170', 'fr170m'):
            for name in ('compiler.json', device + '.bin'):
                relative = Path('Devices') / device / name
                archive.add(base / relative, arcname=relative.as_posix())
    encoded = base64.b64encode(data.getvalue())
    mid = len(encoded) // 2
    if mid + 1 >= 48000:
        raise ValueError('Profile archive exceeds the two secret limit')
    for index, part in enumerate((encoded[:mid], encoded[mid:]), 1):
        subprocess.run(['gh', 'secret', 'set', f'CIQ_PROFILES_{index}', '-R', repo],
                       input=part, check=True)

if __name__ == '__main__':
    provision(Path(sys.argv[1]), sys.argv[2])
