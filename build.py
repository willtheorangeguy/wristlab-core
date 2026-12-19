from pathlib import Path
import subprocess,sys,os,zipfile,concurrent.futures
os.chdir(Path(__file__).parent)
def build(p):
    for device in ('fr170m','fr170'):
        subprocess.run([sys.executable,'scripts/ciq.py','sideload','--key',str(Path('dev.der').resolve())],cwd=p,env=dict(os.environ,CIQ_DEVICE=device),check=True)
        prg=next(f for f in (p/'build').glob('WL*.prg') if '-' not in f.name)
        desc=prg.with_name(prg.stem+'-settings.json')
        folder=p/'scripts/sideload-settings'
        (folder/desc.name).write_bytes(desc.read_bytes())
        with zipfile.ZipFile(p/'build'/(prg.stem+'-'+device+'.zip'),'w') as z:
            for f in [prg,p/'README.md',*folder.glob('*.java'),*folder.glob('*.cmd'),desc]:
                z.write(f,f.name)
with concurrent.futures.ThreadPoolExecutor(3) as pool:
    list(pool.map(build,[p.parent for p in Path('..').glob('garmin-*/logo.png') if (p.parent/'source/core/App.mc').exists()]))

for device in ('fr170','fr170m'):
    archives=list(Path('..').glob('garmin-*/build/WL*-'+device+'.zip'))
    assert len(archives)==8
    with zipfile.ZipFile('build/WristLab-'+device+'.zip','w',8) as output:
        for f in archives:
            with zipfile.ZipFile(f) as z:
                assert len(z.namelist())==5 and not z.testzip()
                for n in z.namelist():
                    output.writestr(f.stem+'/'+n,z.read(n))
