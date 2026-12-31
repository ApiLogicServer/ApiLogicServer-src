import AVFoundation
// mux <picture.mp4> <voice.m4a> <out.mp4>
@main struct M { static func main() async throws { let a=CommandLine.arguments.map{URL(fileURLWithPath:$0)}
 let c=AVMutableComposition(); let v=AVURLAsset(url:a[1]), s=AVURLAsset(url:a[2]); let dv=try await v.load(.duration), ds=try await s.load(.duration)
 try c.addMutableTrack(withMediaType:.video,preferredTrackID:1)!.insertTimeRange(CMTimeRange(start:.zero,duration:dv),of:try await v.loadTracks(withMediaType:.video)[0],at:.zero)
 try c.addMutableTrack(withMediaType:.audio,preferredTrackID:2)!.insertTimeRange(CMTimeRange(start:.zero,duration:min(dv,ds)),of:try await s.loadTracks(withMediaType:.audio)[0],at:.zero)
 let e=AVAssetExportSession(asset:c,presetName:AVAssetExportPresetPassthrough)!; try await e.export(to:a[3],as:.mp4); print("joined",CMTimeGetSeconds(dv),CMTimeGetSeconds(ds)) } }
