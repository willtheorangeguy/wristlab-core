"""Build public assets from the checked-out release tag, without local user settings."""
import hashlib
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


def build():
    version = ET.parse(ROOT / 'manifest.xml').getroot()[0].attrib['version']
    if sys.argv[1] != 'v' + version:
        raise SystemExit('The release tag must match the manifest version')
    release.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=release.parent) as tmp:
        out = Path(tmp)
        sample = out / (name + '.SET')
        for device in ('fr170', 'fr170m'):
            run(sys.executable, 'scripts/ciq.py', 'sideload', env=dict(os.environ, CIQ_DEVICE=device))
            binary = ROOT / 'build' / (name + '.prg')
            descriptor = binary.with_name(name + '-settings.json')
            shutil.copyfile(binary, out / f'{name}-{device}.prg')
            if not sample.exists():
                jar = sdk_path() / 'bin/monkeybrains.jar'
                run('javac', '-cp', jar, '-d', tmp, java, 'scripts/Sample.java')
                run('java', '-cp', os.pathsep.join([str(jar), tmp]), 'Sample',
                    descriptor, sample, stdin=subprocess.DEVNULL)
                if b'wristlab.example.com' not in sample.read_bytes():
                    raise ValueError('Invalid example settings')
                shutil.copyfile(descriptor, out / descriptor.name)
            if descriptor.read_bytes() != (out / descriptor.name).read_bytes():
                raise ValueError('Device settings differ')
            with zipfile.ZipFile(out / f'{name}-{device}.zip', 'w', zipfile.ZIP_DEFLATED) as bundle:
                for file in [binary, java, launcher, descriptor, ROOT/'README.md',
                             ROOT/'PRIVACY.md', ROOT/'CHANGELOG.md']:
                    bundle.write(file, file.name)
                bundle.write(sample, 'example/' + sample.name)
        run(sys.executable, 'scripts/ciq.py', 'package')
        package = ROOT / 'build' / (name + '-preview.iq')
        shutil.copyfile(package, out / package.name)
        shutil.copyfile(java, out / java.name)
        shutil.copyfile(launcher, out / launcher.name.replace(' ', '.'))
        assets = sorted(p for p in out.iterdir() if p.suffix != '.class')
        if len(assets) != 9 or any(not f.stat().st_size for f in assets):
            raise ValueError('Incomplete release')
        sums = out / 'SHA256SUMS.txt'
        sums.write_bytes(''.join(hashlib.sha256(f.read_bytes()).hexdigest() + '  ' +
                                 f.name + '\n' for f in assets).encode())
        for file in [*assets, sums]:
            shutil.copyfile(file, release / file.name)


if __name__ == '__main__':
    build()
