import AVFoundation
import Foundation

let path = CommandLine.arguments.count > 1 ? CommandLine.arguments[1] : ""
let url = URL(fileURLWithPath: path)
let sem = DispatchSemaphore(value: 0)
Task {
    let asset = AVURLAsset(url: url)
    do {
        let duration = try await asset.load(.duration).seconds
        let video = try await asset.loadTracks(withMediaType: .video)
        let audio = try await asset.loadTracks(withMediaType: .audio)
        var width = 0.0, height = 0.0, fps = 0.0
        if let track = video.first {
            let size = try await track.load(.naturalSize)
            width = size.width; height = size.height
            fps = Double(try await track.load(.nominalFrameRate))
        }
        print(String(format: "duration=%.3fs width=%.0f height=%.0f fps=%.2f video_tracks=%d audio_tracks=%d", duration, width, height, fps, video.count, audio.count))
    } catch {
        print("probe error: \(error.localizedDescription)")
        exit(2)
    }
    sem.signal()
}
sem.wait()
