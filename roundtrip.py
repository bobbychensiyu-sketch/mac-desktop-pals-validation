# chen siyu
from pathlib import Path
import hashlib, subprocess, tempfile, json, zipfile
Path('proof').mkdir(exist_ok=True)
themes=sorted(Path('samples').resolve().iterdir())
assert len(themes)==30
with tempfile.TemporaryDirectory(dir=Path.cwd()) as tmp:
    home=Path(tmp)
    targets=home/'targets'
    for i,theme in enumerate(themes,1):
        assert theme.name[:2]==f'{i:02}'
        (targets/theme.name[:2]/'工作').mkdir(parents=True)
    def capture(step):
        subprocess.run(['./readback',targets,step],check=True)
    capture('before')
    for mode,num,verb in [('apply','04','更换'),('reset','05','还原')]:
        for theme in themes:
            file,=theme.glob(num+'-*.command')
            code=file.read_text().split("<<'DESKPALS'\n")[1].rsplit('\nDESKPALS',1)[0]
            assert hashlib.sha256(code.encode()).hexdigest()=='b60f22d16523215f99bec578894cd34044a7c2d7fea263c28cf18a4d8660c0fe'
            with zipfile.ZipFile('folder-patch.zip') as z:
                entry=z.getinfo(file.name)
                assert (entry.external_attr >> 16) & 0o111
                script=z.read(entry).decode()
            body=script.split("<<'DESKPALS'\n")[1].rsplit('\nDESKPALS',1)[0]
            assert body==Path('folder.js').read_text().rstrip('\n')
            subprocess.run(['/bin/bash','-n'],input=script,text=True,check=True)
            dest=targets/theme.name[:2]/'工作'
            app="""{chooseFromList:function(){return ['按文件夹名称匹配']},chooseFolder:function(){return [%s]},displayDialog:function(x){console.log(x)}}""" % json.dumps(str(dest))
            script=script.replace('Application.currentApplication()',app).replace('ObjC.unwrap($.NSHomeDirectory())',json.dumps(str(home)))
            file.write_text(script)
            file.chmod(0o755)
            result=subprocess.run([file],text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=20)
            print('SCRIPT',theme.name,mode,result.stdout.strip(),flush=True)
            assert result.returncode==0 and '已'+verb+' 1 个文件夹，保留或跳过 0 个。' in result.stdout
        capture(mode)
    print('30 script apply + reset cycles verified using isolated paths and simulated dialog inputs.')
