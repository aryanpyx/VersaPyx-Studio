import React, { useEffect, useState } from "react";
import { Crop, Film, Scissors, Sparkles, Video, Wand2 } from "lucide-react";
import { fetchGeneratedShorts, repurposeMedia, restoreVideo, startYoutubeClipJob } from "../api";

interface ClipperHubPanelProps {
  mediaAssets: any[];
  onStartJob: (jobId: string, label: string) => void;
  onImportVideoToNle: (videoPath: string) => void;
  onStatusMsg: (msg: string) => void;
}

export const ClipperHubPanel: React.FC<ClipperHubPanelProps> = ({
  mediaAssets,
  onStartJob,
  onImportVideoToNle,
  onStatusMsg,
}) => {
  const [ytUrl, setYtUrl] = useState("https://youtu.be/169ZzvPxvvM");
  const [clipCount, setClipCount] = useState(5);
  const [minSec, setMinSec] = useState(20);
  const [maxSec, setMaxSec] = useState(40);
  const [manifests, setManifests] = useState<any[]>([]);
  const [selectedVideoPath, setSelectedVideoPath] = useState("");
  const [upscale1080, setUpscale1080] = useState(false);
  const [deinterlace, setDeinterlace] = useState(false);

  const videos = mediaAssets.filter((a) => a.kind === "video");

  const reloadShorts = () => {
    fetchGeneratedShorts()
      .then((res) => setManifests(res.manifests || []))
      .catch(() => {});
  };

  useEffect(() => {
    reloadShorts();
  }, []);

  useEffect(() => {
    if (!selectedVideoPath && videos.length > 0) {
      setSelectedVideoPath(videos[0].path);
    }
  }, [videos, selectedVideoPath]);

  return (
    <div style={{ padding: 16, overflowY: "auto", height: "100%", display: "flex", flexDirection: "column", gap: 14 }}>
      {/* Top Row: YouTube Clipper + Smart Repurposer / Restorer */}
      <div style={{ display: "grid", gridTemplateColumns: "1.2fr 0.8fr", gap: 14 }}>
        <div className="card" style={{ marginBottom: 0 }}>
          <strong style={{ fontSize: 13, display: "flex", alignItems: "center", gap: 8, color: "#f87171", marginBottom: 8 }}>
            <Video size={16} /> YOUTUBE LIVESTREAM → 9:16 VIRAL SHORTS CLIPPER
          </strong>
          <div style={{ fontSize: 11.5, color: "#94a3b8", marginBottom: 10 }}>
            Extracts top highlight moments, tracks streamer corner facecams with <b>YuNet ONNX</b>, renders 9:16 split-screen layouts in Remotion 4, and generates word-level captions.
          </div>
          <div style={{ display: "grid", gridTemplateColumns: "1fr 80px 80px 80px", gap: 8, marginBottom: 10 }}>
            <div>
              <div style={{ fontSize: 10, color: "#94a3b8", marginBottom: 3 }}>YOUTUBE / STREAM URL</div>
              <input className="input" value={ytUrl} onChange={(e) => setYtUrl(e.target.value)} placeholder="https://youtu.be/..." />
            </div>
            <div>
              <div style={{ fontSize: 10, color: "#94a3b8", marginBottom: 3 }}>CLIPS</div>
              <input className="input" type="number" min={1} max={10} value={clipCount} onChange={(e) => setClipCount(Number(e.target.value))} />
            </div>
            <div>
              <div style={{ fontSize: 10, color: "#94a3b8", marginBottom: 3 }}>MIN (S)</div>
              <input className="input" type="number" min={10} max={55} value={minSec} onChange={(e) => setMinSec(Number(e.target.value))} />
            </div>
            <div>
              <div style={{ fontSize: 10, color: "#94a3b8", marginBottom: 3 }}>MAX (S)</div>
              <input className="input" type="number" min={15} max={90} value={maxSec} onChange={(e) => setMaxSec(Number(e.target.value))} />
            </div>
          </div>
          <button
            className="btn btn-primary"
            disabled={!ytUrl.trim()}
            onClick={async () => {
              const { job_id } = await startYoutubeClipJob(ytUrl, clipCount, minSec, maxSec);
              onStartJob(job_id, `Clipping ${clipCount} Shorts from YouTube...`);
            }}
          >
            <Scissors size={14} /> Extract {clipCount} Vertical 9:16 Clips
          </button>
        </div>

        {/* Right: Smart Reframe + Restoration */}
        <div className="card" style={{ marginBottom: 0 }}>
          <strong style={{ fontSize: 13, display: "flex", alignItems: "center", gap: 8, color: "#38bdf8", marginBottom: 8 }}>
            <Crop size={15} /> SMART REFRAME &amp; VIDEO RESTORATION
          </strong>
          <div style={{ fontSize: 10, color: "#94a3b8", marginBottom: 4 }}>SOURCE VIDEO FROM BIN OR PATH</div>
          <select className="select" value={selectedVideoPath} onChange={(e) => setSelectedVideoPath(e.target.value)} style={{ marginBottom: 8 }}>
            {videos.length === 0 ? (
              <option value="">Drop or add a video in Media Bin...</option>
            ) : (
              videos.map((v) => (
                <option key={v.asset_id} value={v.path}>
                  {v.filename} ({v.width}x{v.height})
                </option>
              ))
            )}
          </select>

          <div style={{ display: "flex", gap: 6, marginBottom: 10 }}>
            <button
              className="btn"
              style={{ flex: 1 }}
              disabled={!selectedVideoPath}
              onClick={async () => {
                const r = await repurposeMedia(selectedVideoPath, "reels");
                onStatusMsg(`Repurposed 9:16: ${r.output_path}`);
                if (r.output_path) onImportVideoToNle(r.output_path);
              }}
            >
              9:16 Reels + Edit
            </button>
            <button
              className="btn"
              style={{ flex: 1 }}
              disabled={!selectedVideoPath}
              onClick={async () => {
                const r = await repurposeMedia(selectedVideoPath, "square");
                onStatusMsg(`Repurposed 1:1: ${r.output_path}`);
                if (r.output_path) onImportVideoToNle(r.output_path);
              }}
            >
              1:1 Square + Edit
            </button>
          </div>

          <div style={{ display: "flex", gap: 10, fontSize: 11, marginBottom: 8, color: "#cbd5e1" }}>
            <label style={{ display: "flex", alignItems: "center", gap: 5 }}>
              <input type="checkbox" checked={upscale1080} onChange={(e) => setUpscale1080(e.target.checked)} /> Lanczos 1080p
            </label>
            <label style={{ display: "flex", alignItems: "center", gap: 5 }}>
              <input type="checkbox" checked={deinterlace} onChange={(e) => setDeinterlace(e.target.checked)} /> Yadif Deinterlace
            </label>
          </div>

          <button
            className="btn"
            style={{ width: "100%" }}
            disabled={!selectedVideoPath}
            onClick={async () => {
              onStatusMsg("Running conservative hqdn3d + deflicker restoration...");
              const r = await restoreVideo(selectedVideoPath, upscale1080, deinterlace);
              onStatusMsg(`Restored cleanly: ${r.output_path}`);
              if (r.output_path) onImportVideoToNle(r.output_path);
            }}
          >
            <Wand2 size={13} /> Restore &amp; Load in NLE
          </button>
        </div>
      </div>

      {/* Generated Vertical Shorts Gallery */}
      <div className="card" style={{ marginBottom: 0, flex: 1 }}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 10 }}>
          <strong style={{ fontSize: 12, display: "flex", alignItems: "center", gap: 6 }}>
            <Film size={14} color="#fbbf24" /> GENERATED 9:16 REELS &amp; SHORTS ({manifests.reduce((acc, m) => acc + (m.clips?.length || 0), 0)})
          </strong>
          <button className="btn btn-icon" onClick={reloadShorts}>
            Refresh Manifests
          </button>
        </div>

        {manifests.length === 0 ? (
          <div style={{ fontSize: 12, color: "#94a3b8", padding: 14 }}>No Shorts manifests found yet. Paste a YouTube stream URL above to generate viral clips!</div>
        ) : (
          <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fill, minmax(210px, 1fr))", gap: 12 }}>
            {manifests.flatMap((m) => m.clips || []).map((c: any) => (
              <div key={c.clip_id} style={{ background: "#080b13", borderRadius: 12, border: "1px solid rgba(148,163,184,0.16)", padding: 10, display: "flex", flexDirection: "column", gap: 8 }}>
                {c.preview_url && (
                  <video src={`${c.preview_url}#t=1.2`} preload="metadata" controls muted style={{ width: "100%", height: 210, objectFit: "cover", borderRadius: 8, background: "#03050a" }} />
                )}
                <div style={{ fontSize: 11.5, fontWeight: 700, color: "#f8fafc" }}>{c.hook_title || c.clip_id}</div>
                <div style={{ fontSize: 10, color: "#94a3b8" }}>{c.duration_sec}s · {c.layout}</div>
                <button
                  className="btn btn-primary"
                  style={{ width: "100%" }}
                  onClick={() => onImportVideoToNle(c.output_mp4)}
                >
                  <Sparkles size={12} /> Open in NLE Editor
                </button>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};
