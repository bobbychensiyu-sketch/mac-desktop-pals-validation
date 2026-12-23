# chen siyu
import concurrent.futures, hashlib, pathlib, plistlib, re, shlex, subprocess, time, urllib.request, zipfile
from pathlib import Path
url="https://github.com/bobbychensiyu-sketch/mac-desktop-pals-validation/releases/download/samples-v02/"
root=Path("samples")
root.mkdir(exist_ok=True)
manifest=[line.split() for line in Path("SHA256SUMS").read_text().splitlines()]
assert len(manifest)==30
def fetch(pair):
    checksum,name=pair
    assert re.fullmatch(r'theme-\d\d\.zip',name)
    data=None
    for i in range(5):
        try:
            with urllib.request.urlopen(url+name,timeout=60) as r:data=r.read()
            break
        except OSError:
            if i==4:raise
            time.sleep(4)
    assert hashlib.sha256(data).hexdigest()==checksum
    path=Path(name)
    path.write_bytes(data)
    with zipfile.ZipFile(path) as z:
        assert len(z.namelist())==38
        for f in z.infolist():
            assert not f.filename.startswith('/') and '..' not in Path(f.filename).parts
            assert Path(f.filename).suffix in ('.icns','.cape','.command','.webloc')
            if f.filename.endswith('.command'):assert (f.external_attr>>16)&0o111
        z.extractall(root)
with concurrent.futures.ThreadPoolExecutor(5) as pool:list(pool.map(fetch,manifest))
scripts=list(root.rglob('*.command'))
assert len(scripts)==150
snippets=set()
for f in scripts:
    subprocess.run(['/bin/bash','-n',str(f)],check=True)
    text=f.read_text()
    if "<<'DESKPALS'" in text:
        snippets.add(('JavaScript',text.split("<<'DESKPALS'\n")[1].rsplit('\nDESKPALS',1)[0]))
    for line in text.splitlines():
        if '/usr/bin/osascript -e' in line:
            tokens=shlex.split(line)
            src='\n'.join(tokens[i+1] for i,t in enumerate(tokens) if t=='-e')
            assert src
            snippets.add(('AppleScript',src))
for idx,(lang,text) in enumerate(sorted(snippets)):
    subprocess.run(['/usr/bin/osacompile','-l',lang,'-o','snippet-%s.scpt'%idx,'-e',text],check=True)
assert len(snippets)==4,len(snippets)
links=list(root.rglob('*.webloc'))
assert len(links)==30
for link in links:
    assert plistlib.loads(link.read_bytes())['URL']=='https://github.com/alexzielenski/Mousecape/releases/latest'
print('30 archives, 150 shell scripts, 4 distinct native script bodies, 30 links checked. No installers executed.')
