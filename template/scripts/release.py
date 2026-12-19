"""Compile the manifest and ship one PRG per distinct signed payload."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
import zipfile

from ciq import ROOT, sdk_path

helper = ROOT / 'scripts/sideload-settings'
java = next(helper.glob('Configure*.java'))
launcher = next(helper.glob('Configure*.cmd'))
name = java.stem.removeprefix('Configure')
release = ROOT / 'build/release-assets'


def run(*args, **kwargs):
    subprocess.run(args, cwd=ROOT, check=True, **kwargs)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def group_builds(builds):
    groups = {}
    for device, data in builds.items():
        if not data:
            raise ValueError('Empty binary for ' + device)
        groups.setdefault(sha(data), []).append(device)
    mapping = {}
    for group in groups.values():
        suffix = '' if 'fr170' in group or len(groups) == 1 else '-' + min(group)
        for device in group:
            mapping[device] = name + suffix + '.prg'
    return mapping


def table(devices, mapping):
    lines = ['## Watch compatibility', '',
             'Built for Connect IQ 5.2 or newer. These are compiler targets, not a list of hardware tests.',
             'Use the file for your row. The Setup ZIP contains the same builds under folders named after each file.',
             f'For USB installation the filename must be `{name}.prg` so it matches the settings.', '',
             '| Watch | SDK profile | Download |', '|---|---|---|']
    for device in sorted(devices, key=devices.get):
        lines.append(f'| {devices[device]} | `{device}` | `{mapping[device]}` |')
    return '\n'.join(lines) + '\n'


def build():
    manifest = ET.parse(ROOT / 'manifest.xml').getroot()[0]
    if sys.argv[1] != 'v' + manifest.attrib['version']:
        raise SystemExit('The release tag must match the manifest version')
    devices = json.loads(Path(__file__).with_name('devices.json').read_text(encoding='utf-8'))
    targets = [item.attrib['id'] for item in manifest.findall('.//{*}product')]
    if sorted(targets) != sorted(devices) or 'fr170' not in targets:
        raise ValueError('Device labels and manifest must match and include fr170')
    builds = {}
    release.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=release.parent) as tmp:
        out = Path(tmp) / 'assets'
        out.mkdir()
        sample = out / (name + '.SET')
        descriptor = Path(tmp) / (name + '-settings.json')
        binary = ROOT / 'build' / (name + '.prg')
        for device in sorted(targets, key=lambda d: d == 'fr170'):
            run(sys.executable, 'scripts/ciq.py', 'sideload', env=dict(os.environ, CIQ_DEVICE=device))
            builds[device] = binary.read_bytes()
            generated = binary.with_name(descriptor.name)
            if not descriptor.exists():
                shutil.copyfile(generated, descriptor)
            if descriptor.read_bytes() != generated.read_bytes():
                raise ValueError('Device settings differ for ' + device)

        jar = sdk_path() / 'bin/monkeybrains.jar'
        run('javac', '-cp', jar, '-d', tmp, java, 'scripts/Sample.java')
        run('java', '-cp', os.pathsep.join([str(jar), tmp]), 'Sample',
            descriptor, sample, stdin=subprocess.DEVNULL)
        if b'wristlab.example.com' not in sample.read_bytes():
            raise ValueError('Invalid example settings')
        run(sys.executable, 'scripts/ciq.py', 'package')
        shutil.copyfile(ROOT / 'build' / (name + '-preview.iq'), out / (name + '.iq'))
        mapping = group_builds(builds)
        for device, filename in mapping.items():
            dest = out / filename
            if not dest.exists():
                dest.write_bytes(builds[device])
            if dest.read_bytes() != builds[device]:
                raise ValueError('Binary collision for ' + device)
        guide = table(devices, mapping)
        with zipfile.ZipFile(out / (name + '-Setup.zip'), 'w', zipfile.ZIP_DEFLATED) as bundle:
            bundle.writestr('COMPATIBILITY.md', guide.encode())
            for file in sorted(out.glob('*.prg')):
                folder = '' if len(set(mapping.values())) == 1 else file.stem + '/'
                bundle.write(file, folder + binary.name)
            for file in [java, launcher, descriptor, ROOT/'README.md', ROOT/'PRIVACY.md', ROOT/'CHANGELOG.md']:
                bundle.write(file, file.name)
            bundle.write(sample, 'example/' + sample.name)
        assets = sorted(out.iterdir())
        if len(assets) != len(set(mapping.values())) + 3 or any(not f.stat().st_size for f in assets):
            raise ValueError('Incomplete release')
        (out/'SHA256SUMS.txt').write_bytes(''.join(sha(f.read_bytes()) + '  ' +
                                         f.name + '\n' for f in assets).encode())
        for old in release.iterdir():
            if old.is_file() and (old.name.startswith(name) or old.name in ('SHA256SUMS.txt','COMPATIBILITY.md')):
                old.unlink()
        for file in out.iterdir():
            shutil.copyfile(file, release / file.name)
        (release/'COMPATIBILITY.md').write_bytes(guide.encode())


if __name__ == '__main__':
    build()
