"""Build the same deduplicated sideload kits as GitHub Releases."""
import concurrent.futures
import os
from pathlib import Path
import subprocess
import sys
import xml.etree.ElementTree as ET
import zipfile

root = Path(__file__).resolve().parent
apps = sorted(f.parents[2] for f in root.parent.glob("garmin-*/source/core/App.mc"))


def build(app):
    tag = "v" + ET.parse(app / "manifest.xml").getroot()[0].attrib["version"]
    env = dict(os.environ)
    env.setdefault("CONNECTIQ_KEY", str(root / "dev.der"))
    subprocess.run([sys.executable, "scripts/release.py", tag], cwd=app, env=env, check=True)
    kit, = (app / "build/release-assets").glob("*-Setup.zip")
    return kit


if __name__ == "__main__":
    if len(apps) != 8:
        raise SystemExit("Expected eight sibling WristLab repositories")
    with concurrent.futures.ThreadPoolExecutor(2) as pool:
        kits = list(pool.map(build, apps))
    (root / "build").mkdir(exist_ok=True)
    with zipfile.ZipFile(root / "build/WristLab-Setup.zip", "w", zipfile.ZIP_DEFLATED) as output:
        for kit in kits:
            with zipfile.ZipFile(kit) as source:
                for entry in source.namelist():
                    output.writestr(kit.stem + "/" + entry, source.read(entry))
