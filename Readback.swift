// chen siyu
import AppKit
import Foundation

let ws = NSWorkspace.shared
let root = URL(fileURLWithPath:CommandLine.arguments[1],isDirectory:true)
let stage = CommandLine.arguments[2]
let fm=FileManager.default
func render(_ image:NSImage) throws -> Data {
    var rect=NSRect(x:0,y:0,width:128,height:128)
    let cg=image.cgImage(forProposedRect:&rect,context:nil,hints:nil)!
    let ctx=CGContext(data:nil,width:128,height:128,bitsPerComponent:8,bytesPerRow:512,space:CGColorSpaceCreateDeviceRGB(),bitmapInfo:CGImageAlphaInfo.premultipliedLast.rawValue)!
    ctx.draw(cg,in:rect)
    let rep=NSBitmapImageRep(cgImage:ctx.makeImage()!)
    return rep.representation(using:.png,properties:[:])!
}
for folder in try fm.contentsOfDirectory(at:root,includingPropertiesForKeys:nil).sorted(by:{$0.path<$1.path}) {
    let path=folder.appendingPathComponent("工作").path
    let png=try render(ws.icon(forFile:path))
    let prefix="proof/"+folder.lastPathComponent+"-"
    try png.write(to:URL(fileURLWithPath:prefix+stage+".png"))
    if stage != "before" {
        let before=try Data(contentsOf:URL(fileURLWithPath:prefix+"before.png"))
        if (png == before) != (stage == "reset") { print("Unexpected readback",folder.lastPathComponent,stage);exit(1) }
    }
}
print("NSWorkspace readback OK",stage)
