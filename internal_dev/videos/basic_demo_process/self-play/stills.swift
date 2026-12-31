import AVFoundation
import AppKit
@main struct M { static func main() async throws { let a=CommandLine.arguments
 let u=AVURLAsset(url:URL(fileURLWithPath:a[1])); let g=AVAssetImageGenerator(asset:u); g.maximumSize=CGSize(width:800,height:450); g.requestedTimeToleranceBefore = .zero; g.requestedTimeToleranceAfter = .zero
 for t in try await u.load(.tracks) { print(t.mediaType.rawValue, CMTimeGetSeconds(try await t.load(.timeRange).duration)) }
 for x in a.dropFirst(3) { let c=try await g.image(at:CMTime(seconds:Double(x)!,preferredTimescale:600)).image
  try NSBitmapImageRep(cgImage:c).representation(using:.jpeg,properties:[:])!.write(to:URL(fileURLWithPath:a[2]+"/"+x+".jpg")) } } }
