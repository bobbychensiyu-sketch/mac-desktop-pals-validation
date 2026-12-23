# chen siyu
import hashlib, plistlib, shlex, subprocess, sys, zipfile
from pathlib import Path
root=Path("samples")
root.mkdir()
folder=Path(sys.argv[1])
manifest=[line.split("  ",1) for line in Path("SHA256SUMS").read_text().splitlines()]
assert len(manifest)==30
for checksum,name in manifest:
    path=folder/name
    if hashlib.sha256(path.read_bytes()).hexdigest()!=checksum:
        raise ValueError("Checksum mismatch: "+name)
    with zipfile.ZipFile(path) as z:
        entries=[f for f in z.infolist() if Path(f.filename).suffix in ('.icns','.cape','.command','.webloc')]
        assert len(entries)==38
        for f in entries:
            assert not f.filename.startswith('/') and '..' not in Path(f.filename).parts
            if f.filename.endswith('.command'):assert (f.external_attr>>16)&0o111
            z.extract(f,root)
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
