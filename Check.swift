// chen siyu
import Foundation
import AppKit
import ImageIO
import Darwin

let root = URL(fileURLWithPath: CommandLine.arguments[1], isDirectory: true)
let fm = FileManager.default
let ws = NSWorkspace.shared
let work = fm.temporaryDirectory.appendingPathComponent("icon-test-" + UUID().uuidString, isDirectory:true)
try fm.createDirectory(at:work,withIntermediateDirectories:false)
defer { try? fm.removeItem(at: work) }
enum Issue: Error { case invalid(String) }
func check(_ condition:Bool, _ msg:String) throws {
    if !condition { throw Issue.invalid(msg) }
}
func png(_ data:Data, _ width:Int, _ height:Int) throws -> CGImage {
    guard let src=CGImageSourceCreateWithData(data as CFData,nil),
          let image=CGImageSourceCreateImageAtIndex(src,0,[kCGImageSourceShouldCacheImmediately:true] as CFDictionary),
          image.width==width, image.height==height else { throw Issue.invalid("ImageIO \(width)x\(height)") }
    return image
}
func sample(_ img:NSImage) throws -> [UInt8] {
    var rect=NSRect(x:0,y:0,width:128,height:128)
    guard let cg=img.cgImage(forProposedRect:&rect,context:nil,hints:nil),
          let ctx=CGContext(data:nil,width:128,height:128,bitsPerComponent:8,bytesPerRow:512,space:CGColorSpaceCreateDeviceRGB(),bitmapInfo:CGImageAlphaInfo.premultipliedLast.rawValue) else {throw Issue.invalid("render")}
    ctx.draw(cg,in:rect)
    return Array(UnsafeBufferPointer(start:ctx.data!.assumingMemoryBound(to:UInt8.self),count:65536))
}
func diff(_ a:[UInt8],_ b:[UInt8])->Double {
    var total=0
    for i in a.indices {total += abs(Int(a[i])-Int(b[i]))}
    return Double(total)/Double(a.count)
}
func inspectICNS(_ url:URL) throws {
    let sizes=["icp4":16,"icp5":32,"icp6":64,"ic07":128,"ic08":256,"ic09":512,"ic10":1024,"ic11":32,"ic12":64,"ic13":256,"ic14":512]
    let d=try Data(contentsOf:url)
    func length(_ i:Int)->Int {d[i..<i+4].reduce(0){$0*256+Int($1)}}
    try check(d.count>=8 && d.prefix(4)==Data("icns".utf8) && length(4)==d.count,"header")
    var pos=8,seen=Set<String>()
    while pos<d.count {
        try check(pos+8<=d.count,"bounds")
        let key=String(decoding:d[pos..<pos+4],as:UTF8.self),len=length(pos+4)
        guard let size=sizes[key],len>8,pos+len<=d.count,seen.insert(key).inserted else {throw Issue.invalid("chunk \(key)")}
        _ = try png(d.subdata(in:pos+8..<pos+len),size,size)
        pos+=len
    }
    try check(seen.count==11,"layer count")
    guard let original=NSImage(data:d),original.isValid else {throw Issue.invalid("NSImage ICNS")}
    let expected=try sample(original)
    let dir=work.appendingPathComponent(UUID().uuidString,isDirectory:true)
    try fm.createDirectory(at:dir,withIntermediateDirectories:false)
    defer { try? fm.removeItem(at:dir) }
    let before=try sample(ws.icon(forFile:dir.path))
    try check(ws.setIcon(original,forFile:dir.path,options:[]),"setIcon")
    var changed=false,correct=false
    for wait in [0.0,0.06,0.2] {
        if wait>0 {Thread.sleep(forTimeInterval:wait)}
        let after=try sample(ws.icon(forFile:dir.path))
        changed=diff(after,before)>1
        correct=diff(after,expected)<diff(after,before)
        if changed && correct {break}
    }
    let restored=ws.setIcon(nil,forFile:dir.path,options:[])
    var equal=false
    for wait in [0.0,0.06,0.2] {
        if wait>0 {Thread.sleep(forTimeInterval:wait)}
        if diff(try sample(ws.icon(forFile:dir.path)),before)<1 {equal=true;break}
    }
    try check(restored && equal,"restore")
    try check(changed && correct,"system readback")
}
struct Cape: Decodable {
    struct Entry: Decodable {
        let FrameCount:Int,FrameDuration:Double,HotSpotX:Double,HotSpotY:Double,PointsWide:Double,PointsHigh:Double,Representations:[Data]
    }
    let Cursors:[String:Entry]
}
func inspectCape(_ url:URL) throws -> Int {
    let data=try Data(contentsOf:url)
    let theme=try PropertyListDecoder().decode(Cape.self,from:data)
    try check(theme.Cursors.count==44,"cursor keys")
    let expected=url.lastPathComponent.hasPrefix("01-") ? 12:1
    var seen=Set<Data>(),made=0
    for (_,item) in theme.Cursors {
        try check(item.FrameCount==expected && item.FrameDuration>0 && item.PointsWide==40 && item.PointsHigh==40 && item.Representations.count==2,"dimensions")
        let hot=NSPoint(x:item.HotSpotX,y:item.HotSpotY)
        try check(NSRect(x:0,y:0,width:40,height:40).contains(hot),"hotspot")
        if !seen.insert(item.Representations[0]).inserted {continue}
        for (idx,bytes) in item.Representations.enumerated() {
            let size=(idx+1)*40
            let sheet=try png(bytes,size,size*expected)
            for frame in 0..<expected {
                guard let cg=sheet.cropping(to:CGRect(x:0,y:frame*size,width:size,height:size)) else {throw Issue.invalid("crop")}
                let img=NSImage(cgImage:cg,size:NSSize(width:40,height:40))
                let cur=NSCursor(image:img,hotSpot:hot)
                try check(cur.image.isValid && abs(cur.hotSpot.x-hot.x)<1 && abs(cur.hotSpot.y-hot.y)<1,"NSCursor")
                made+=1
            }
        }
    }
    try check(seen.count==19,"unique cursors")
    return made
}
var icons=0,capes=0,frames=0,errors=0
let folders=try fm.contentsOfDirectory(at:root,includingPropertiesForKeys:nil).sorted{$0.path<$1.path}
for folder in folders {
    let files=fm.enumerator(at:folder,includingPropertiesForKeys:nil)!.allObjects.compactMap{$0 as? URL}
    for url in files {
        do {
            try autoreleasepool {
                if url.pathExtension=="icns" {try inspectICNS(url);icons+=1}
                if url.pathExtension=="cape" {frames+=try inspectCape(url);capes+=1}
            }
        } catch {
            errors+=1
            if errors<=12 { print("FAIL",folder.lastPathComponent,url.lastPathComponent,error) }
        }
    }
    print("CHECK",folder.lastPathComponent,"cumulative icons",icons,"themes",capes,"cursor images",frames,"errors",errors)
    fflush(stdout)
    if errors>=30 {break}
}
let result="macOS \(ProcessInfo.processInfo.operatingSystemVersionString) | ICNS round trips \(icons) | ImageIO layers \(icons*11) | .cape \(capes) | NSCursor \(frames) | failures \(errors)"
print(result)
if let path=ProcessInfo.processInfo.environment["GITHUB_STEP_SUMMARY"] {
    try (result+"\n").write(toFile:path,atomically:false,encoding:.utf8)
}
if errors>0 || folders.count != 30 || icons != 900 || capes != 60 || frames != 14820 { exit(1) }
