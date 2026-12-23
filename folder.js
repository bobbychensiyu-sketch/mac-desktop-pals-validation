// chen siyu
ObjC.import('AppKit')
function run(argv){
 const base=argv[0],reset=argv[1]==='reset',app=Application.currentApplication()
 app.includeStandardAdditions=true
 const fm=$.NSFileManager.defaultManager,ws=$.NSWorkspace.sharedWorkspace
 const label='桌面伙伴 · Finder',pick='选择一个或多个普通文件夹',home=ObjC.unwrap($.NSHomeDirectory())
 const receipts=home+'/Library/Application Support/DeskPalsMac/FolderReceipts'
 const names=['通用','工作','学习','图片','影片','音乐','下载','收藏','游戏','设计','私人','重要']
 function msg(x){app.displayDialog(x,{withTitle:label,buttons:['好'],defaultButton:'好'})}
 function info(p){
   const attr=fm.attributesOfItemAtPathError(p,Ref())
   if(!attr || !attr.js)return null
   const val=k=>ObjC.unwrap(attr.objectForKey(k))
   const date=attr.objectForKey('NSFileModificationDate')
   return {key:String(val('NSFileSystemNumber'))+'-'+String(val('NSFileSystemFileNumber')),kind:val('NSFileType'),stamp:String(date.timeIntervalSince1970)}
 }
 function fileStamp(p){
   if(!fm.fileExistsAtPath(p))return ''
   const rec=info(p)
   if(!rec||rec.kind!=='NSFileTypeRegular')return 'foreign'
   return rec.key+'-'+rec.stamp
 }
 function read(f){
   if(!fm.fileExistsAtPath(f))return ''
   return ObjC.unwrap($.NSString.stringWithContentsOfFileEncodingError(f,$.NSUTF8StringEncoding,Ref()))||''
 }
 function write(f,s){return $(s).writeToFileAtomicallyEncodingError(f,true,$.NSUTF8StringEncoding,Ref())}
 function auto(name){
   const rules=[/工作|办公|work|project/i,/学习|学校|课程|study|school/i,/图|照片|photo|image/i,/影片|视频|movie|video/i,/音乐|music/i,/下载|download/i,/收藏|favorite/i,/游戏|game/i,/设计|素材|design/i,/私人|个人|private/i,/重要|important/i]
   for(let i=0;i<rules.length;i++)if(rules[i].test(name))return i+1
   return 0
 }
 let selected,choice
 try{
   if(!reset){
    let v=app.chooseFromList(['按文件夹名称匹配'].concat(names),{withTitle:label,withPrompt:'为选中的文件夹使用哪种图标？',defaultItems:['按文件夹名称匹配']})
    if(!v||!v.length)return
    choice=names.indexOf(String(v[0]))
   }
   selected=app.chooseFolder({withPrompt:(reset?'还原本系列图标 · ':'更换图标 · ')+pick,multipleSelectionsAllowed:true})
 }catch(e){if(e.errorNumber===-128||String(e).indexOf('-128')>=0)return;throw e}
 if(!selected||!selected.length)return
 if(!fm.createDirectoryAtPathWithIntermediateDirectoriesAttributesError(receipts,true,$.NSDictionary.dictionary,Ref())){msg('无法保存文件夹换装记录。');return}
 let ok=0,skip=0,manual=0
 for(let i=0;i<selected.length;i++)try{
   const folder=String(selected[i]).replace(/\/+$/,'')
   if(!folder||folder===home||/^\/(System|Library|Applications|private|usr|bin|sbin|Users$|Volumes$)(\/|$)/.test(folder)||/\.(app|bundle|framework|photoslibrary|kext|pkg|sparsebundle|icloud)$/i.test(folder)){skip++;continue}
   const folderInfo=info(folder)
   if(!folderInfo||folderInfo.kind!=='NSFileTypeDirectory'||!fm.isWritableFileAtPath(folder)){skip++;continue}
   const record=receipts+'/'+folderInfo.key+'.txt',icon=folder+'/Icon\r'
   const stamp=fileStamp(icon),previous=read(record)
   if(stamp==='foreign'||(stamp&&previous!==stamp)||(reset&&!stamp)){skip++;continue}
   let img=$()
   if(!reset){
     const j=choice<0?auto(folder.substring(folder.lastIndexOf('/')+1)):choice
     const file=base+'/02-文件夹图标/'+('0'+(j+1)).slice(-2)+'-'+names[j]+'.icns'
     if(!fm.fileExistsAtPath(file)){skip++;continue}
     img=$.NSImage.alloc.initWithContentsOfFile(file)
     if(!img||!img.isValid){skip++;continue}
   }
   if(!ws.setIconForFileOptions(img,folder,0)){skip++;continue}
   if(reset){write(record,'');ok++;continue}
   let newStamp=fileStamp(icon)
   for(let n=0;!newStamp&&n<5;n++){$.NSThread.sleepForTimeInterval(.1);newStamp=fileStamp(icon)}
   if(!newStamp||newStamp==='foreign'||!write(record,newStamp))manual++
   else ok++
 }catch(e){skip++}
 msg((reset?'已还原 ':'已更换 ')+ok+' 个文件夹，保留或跳过 '+skip+' 个。'+(manual?'\n另有 '+manual+' 个已设置图标，需在 Finder「显示简介」中手动还原。':''))
}
