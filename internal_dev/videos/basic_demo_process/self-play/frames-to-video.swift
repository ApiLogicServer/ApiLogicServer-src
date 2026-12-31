import AVFoundation
import CoreGraphics
import ImageIO
// enc <framesDir> <out.mp4>: H.264, a steady 30 frames a second; each frame holds until the next
let a=CommandLine.arguments; let dir=a[1]
let j=try! JSONSerialization.jsonObject(with:Data(contentsOf:URL(fileURLWithPath:dir+"/list.json"))) as! [String:Any]
let fr=(j["frames"] as! [[Any]]).map{(($0[0] as! NSNumber).doubleValue,$0[1] as! String)}; let end=(j["end"] as! NSNumber).doubleValue
func load(_ n:String)->CGImage{ CGImageSourceCreateImageAtIndex(CGImageSourceCreateWithURL(URL(fileURLWithPath:dir+"/"+n) as CFURL,nil)!,0,nil)! }
let f0=load(fr[0].1), W=f0.width, H=f0.height; let out=URL(fileURLWithPath:a[2])
let w=try! AVAssetWriter(outputURL:out,fileType:.mp4)
let i=AVAssetWriterInput(mediaType:.video,outputSettings:[AVVideoCodecKey:AVVideoCodecType.h264,AVVideoWidthKey:W,AVVideoHeightKey:H,AVVideoCompressionPropertiesKey:[AVVideoAverageBitRateKey:12_000_000,AVVideoMaxKeyFrameIntervalKey:60]])
i.expectsMediaDataInRealTime=false
let ad=AVAssetWriterInputPixelBufferAdaptor(assetWriterInput:i,sourcePixelBufferAttributes:[kCVPixelBufferPixelFormatTypeKey as String:kCVPixelFormatType_32BGRA,kCVPixelBufferWidthKey as String:W,kCVPixelBufferHeightKey as String:H])
w.add(i); w.startWriting(); w.startSession(atSourceTime:.zero)
func buf(_ c:CGImage)->CVPixelBuffer{ var p:CVPixelBuffer?; CVPixelBufferPoolCreatePixelBuffer(nil,ad.pixelBufferPool!,&p); CVPixelBufferLockBaseAddress(p!,[])
 let x=CGContext(data:CVPixelBufferGetBaseAddress(p!),width:W,height:H,bitsPerComponent:8,bytesPerRow:CVPixelBufferGetBytesPerRow(p!),space:CGColorSpaceCreateDeviceRGB(),bitmapInfo:CGImageAlphaInfo.premultipliedFirst.rawValue|CGBitmapInfo.byteOrder32Little.rawValue)!
 x.draw(c,in:CGRect(x:0,y:0,width:W,height:H)); CVPixelBufferUnlockBaseAddress(p!,[]); return p! }
let t0=fr[0].0; var k=0, last = -1; var cur:CVPixelBuffer!; let total=Int((end-t0)*30)
for n in 0..<total { autoreleasepool { let t=t0+Double(n)/30; while k+1<fr.count && fr[k+1].0<=t {k+=1}; if k != last {cur=buf(load(fr[k].1)); last=k}
 while !i.isReadyForMoreMediaData {usleep(2000)}; ad.append(cur,withPresentationTime:CMTime(value:Int64(n),timescale:30)) } }
i.markAsFinished(); let s=DispatchSemaphore(value:0); w.finishWriting{s.signal()}; s.wait(); print(W,H,Double(total)/30,w.status==AVAssetWriter.Status.completed ? "ok":"FAILED \(String(describing:w.error))")
