# chen siyu
from pathlib import Path
import hashlib, subprocess, tempfile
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
            code=Path('folder.js').read_text().rstrip('\n')
            code=code.replace('catch(e){skip++}', 'catch(e){console.log(String(e),String(e.stack));skip++}')
            code=code.replace('Application.currentApplication()', """{chooseFromList:function(){return ['按文件夹名称匹配']},chooseFolder:function(){return [argv[3]]},displayDialog:function(x){console.log(x)}}""").replace('ObjC.unwrap($.NSHomeDirectory())','argv[2]')
            dest=targets/theme.name[:2]/'工作'
            result=subprocess.run(['/usr/bin/osascript','-l','JavaScript','-',theme,mode,home,dest],text=True,input=code,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=20)
            print('SCRIPT',theme.name,mode,result.stdout.strip(),flush=True)
            assert result.returncode==0 and '已'+verb+' 1 个文件夹，保留或跳过 0 个。' in result.stdout
        capture(mode)
    print('30 script apply + reset cycles verified using isolated paths and simulated dialog inputs.')
