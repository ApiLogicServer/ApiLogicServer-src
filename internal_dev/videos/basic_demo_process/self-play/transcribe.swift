import Speech
import AVFoundation
@main struct T { static func main() async throws {
  let have = await SpeechTranscriber.installedLocales; print("installed:", have.map{$0.identifier(.bcp47)})
  guard let loc = have.first(where:{$0.identifier(.bcp47)=="en-US"}) ?? have.first(where:{$0.identifier(.bcp47).hasPrefix("en")}) else { print("no English model installed"); return }
  let t = SpeechTranscriber(locale:loc, transcriptionOptions:[], reportingOptions:[], attributeOptions:[.audioTimeRange])
  let an = SpeechAnalyzer(modules:[t]); let f = try AVAudioFile(forReading:URL(fileURLWithPath:CommandLine.arguments[1]))
  let r = Task { for try await x in t.results { let s = CMTimeGetSeconds(x.range.start), e = CMTimeGetSeconds(x.range.end); print(String(format:"%6.1f-%6.1f ",s,e) + String(x.text.characters)) } }
  if let last = try await an.analyzeSequence(from:f) { try await an.finalizeAndFinish(through:last) } else { await an.cancelAndFinishNow() }
  try await r.value } }
