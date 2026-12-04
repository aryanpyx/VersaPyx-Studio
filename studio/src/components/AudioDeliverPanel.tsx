import React, { useEffect, useState } from "react";
import { Calendar, CheckCircle2, Download, MonitorPlay, Send, Settings, ShieldCheck, Sliders, Sparkles, Volume2 } from "lucide-react";
import {
  fetchPostizIntegrations,
  fetchPostizPosts,
  fetchPostizStatus,
  publishPostizPost,
  savePostizConfig,
} from "../api";

interface AudioDeliverPanelProps {
  projectId: string | null;
  audioMix: Record<string, any>;
  resolution: string;
  fps: number;
  exportFormat: string;
  sixPassReview: any | null;
  outputPath: string | null;
  onChangeResolution: (v: string) => void;
  onChangeFps: (v: 24 | 30 | 60) => void;
  onChangeExportFormat: (v: string) => void;
  onUpdateAudioMix: (patch: Record<string, unknown>) => void;
  onExportEdited: () => void;
  onRunReview: () => void;
  onOpenDesktop: () => void;
}

export const AudioDeliverPanel: React.FC<AudioDeliverPanelProps> = ({
  projectId,
  audioMix,
  resolution,
  fps,
  exportFormat,
  sixPassReview,
  outputPath,
  onChangeResolution,
  onChangeFps,
  onChangeExportFormat,
  onUpdateAudioMix,
  onExportEdited,
  onRunReview,
  onOpenDesktop,
}) => {
  const [voMute, setVoMute] = useState(false);
  const [musicMute, setMusicMute] = useState(false);
  const [postizStatus, setPostizStatus] = useState<any | null>(null);
  const [postizChannels, setPostizChannels] = useState<any[]>([]);
  const [selectedProviders, setSelectedProviders] = useState<string[]>(["youtube", "instagram"]);
  const [selectedChannelIds, setSelectedChannelIds] = useState<string[]>([]);
  const [postizUrl, setPostizUrl] = useState("https://api.postiz.com");
  const [postizKey, setPostizKey] = useState("");
  const [showPostizConfig, setShowPostizConfig] = useState(false);
  const [postCaption, setPostCaption] = useState("Edited inside VersaPyx Studio.");
  const [postType, setPostType] = useState<"draft" | "schedule" | "now">("draft");
  const [scheduledAt, setScheduledAt] = useState("");
  const [postMsg, setPostMsg] = useState("");
  const [recentBundles, setRecentBundles] = useState<any[]>([]);

  const reloadPostiz = () => {
    fetchPostizStatus(false)
      .then((s) => {
        setPostizStatus(s);
        if (s?.base_url) setPostizUrl(s.base_url);
      })
      .catch(() => {});
    fetchPostizIntegrations()
      .then((res) => setPostizChannels(res.integrations || []))
      .catch(() => {});
    fetchPostizPosts()
      .then((res) => setRecentBundles(res.local_bundles || []))
      .catch(() => {});
  };

  useEffect(() => {
    reloadPostiz();
  }, []);

  const voGain = Number(audioMix?.voGain ?? 1.0);
  const musicGain = Number(audioMix?.musicGain ?? 0.58);
  const sfxGain = Number(audioMix?.sfxGain ?? 0.38);
  const targetLufs = Number(audioMix?.targetLufs ?? -14.0);
  const denoiseEnabled = audioMix?.denoiseEnabled !== false;
  const highpassHz = Number(audioMix?.highpassHz ?? 85);

  return (
    <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 14, padding: 14, height: "100%", overflowY: "auto" }}>
      {/* Left: Broadcast Console Audio Mixer + EBU R128 */}
      <div className="card" style={{ marginBottom: 0, display: "flex", flexDirection: "column", gap: 12 }}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
          <strong style={{ fontSize: 13, display: "flex", alignItems: "center", gap: 8 }}>
            <Volume2 size={15} color="#10b981" /> TRACK CONSOLE MIXER &amp; EBU R128
          </strong>
          <span style={{ fontFamily: "JetBrains Mono, monospace", fontSize: 11, color: "#34d399" }}>
            TARGET {targetLufs.toFixed(1)} LUFS · ≤ -1.5 dBTP
          </span>
        </div>

        <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr 1fr", gap: 10 }}>
          {[
            {
              title: "A1 Dialogue / Source",
              val: voMute ? 0 : voGain,
              color: "#38bdf8",
              muted: voMute,
              toggleMute: () => {
                setVoMute(!voMute);
                onUpdateAudioMix({ voGain: !voMute ? 0 : 1.0 });
              },
              onSlide: (v: number) => onUpdateAudioMix({ voGain: v }),
            },
            {
              title: "A2 Music Bed",
              val: musicMute ? 0 : musicGain,
              color: "#8b5cf6",
              muted: musicMute,
              toggleMute: () => {
                setMusicMute(!musicMute);
                onUpdateAudioMix({ musicGain: !musicMute ? 0 : 0.58 });
              },
              onSlide: (v: number) => onUpdateAudioMix({ musicGain: v }),
            },
            {
              title: "A3 Transition SFX",
              val: sfxGain,
              color: "#fbbf24",
              muted: false,
              toggleMute: () => onUpdateAudioMix({ sfxGain: sfxGain > 0 ? 0 : 0.38 }),
              onSlide: (v: number) => onUpdateAudioMix({ sfxGain: v }),
            },
          ].map((ch) => (
            <div key={ch.title} style={{ background: "#090c14", border: "1px solid rgba(148,163,184,0.14)", borderRadius: 10, padding: 10 }}>
              <div style={{ fontSize: 11, fontWeight: 700, color: ch.color, marginBottom: 6 }}>{ch.title}</div>
              <div style={{ height: 6, background: "#141a28", borderRadius: 99, overflow: "hidden", marginBottom: 8 }}>
                <div style={{ width: `${Math.min(100, ch.val * 55)}%`, height: "100%", background: ch.color }} />
              </div>
              <input
                type="range"
                min={0}
                max={2}
                step={0.04}
                value={ch.val}
                onChange={(e) => ch.onSlide(Number(e.target.value))}
                style={{ width: "100%" }}
              />
              <div style={{ display: "flex", justifyContent: "space-between", marginTop: 6, alignItems: "center" }}>
                <span style={{ fontFamily: "JetBrains Mono, monospace", fontSize: 10.5, color: "#94a3b8" }}>{(ch.val * 100).toFixed(0)}%</span>
                <button className={`btn btn-icon ${ch.muted ? "btn-danger" : ""}`} onClick={ch.toggleMute}>
                  {ch.muted ? "Muted" : "Mute"}
                </button>
              </div>
            </div>
          ))}
        </div>

        <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr 1fr", gap: 8 }}>
          <div>
            <div style={{ fontSize: 10, color: "#94a3b8", marginBottom: 4 }}>LOUDNESS TARGET</div>
            <select className="select" value={targetLufs} onChange={(e) => onUpdateAudioMix({ targetLufs: Number(e.target.value) })}>
              <option value={-14}>-14.0 LUFS (Reels / YouTube)</option>
              <option value={-16}>-16.0 LUFS (Documentary / Film)</option>
              <option value={-23}>-23.0 LUFS (Broadcast EBU)</option>
            </select>
          </div>
          <div>
            <div style={{ fontSize: 10, color: "#94a3b8", marginBottom: 4 }}>VOICE HIGH-PASS FILTER</div>
            <select className="select" value={highpassHz} onChange={(e) => onUpdateAudioMix({ highpassHz: Number(e.target.value) })}>
              <option value={0}>Bypassed (0 Hz)</option>
              <option value={85}>Clean Voice (85 Hz)</option>
              <option value={120}>Tight Vocal (120 Hz)</option>
            </select>
          </div>
          <div style={{ display: "flex", flexDirection: "column", justifyContent: "flex-end" }}>
            <label style={{ display: "flex", alignItems: "center", gap: 8, fontSize: 12, cursor: "pointer", padding: "7px 10px", background: "#080a12", borderRadius: 8, border: "1px solid rgba(148,163,184,0.14)" }}>
              <input type="checkbox" checked={denoiseEnabled} onChange={(e) => onUpdateAudioMix({ denoiseEnabled: e.target.checked })} />
              Spectral DeNoise
            </label>
          </div>
        </div>

        {/* 6-Pass Automated QA */}
        <div style={{ borderTop: "1px solid rgba(148,163,184,0.12)", paddingTop: 10 }}>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 8 }}>
            <strong style={{ fontSize: 12, display: "flex", alignItems: "center", gap: 6 }}>
              <ShieldCheck size={14} color="#34d399" /> 6-PASS AUTOMATED QUALITY GATE
            </strong>
            <button className="btn btn-icon" disabled={!projectId} onClick={onRunReview}>
              Run 6-Pass Audit
            </button>
          </div>
          {sixPassReview?.passes ? (
            <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 6 }}>
              {sixPassReview.passes.map((p: any) => (
                <div key={p.pass} style={{ padding: "6px 8px", borderRadius: 8, background: "#080b13", border: `1px solid ${p.passed ? "rgba(16,185,129,0.35)" : "rgba(251,191,36,0.4)"}`, fontSize: 11 }}>
                  <div style={{ display: "flex", justifyContent: "space-between", fontWeight: 700, color: p.passed ? "#34d399" : "#fbbf24" }}>
                    <span>{p.pass}</span>
                    <span>{p.passed ? "PASS" : "WARN"}</span>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <div style={{ fontSize: 11, color: "#94a3b8" }}>Export or click "Run 6-Pass Audit" to inspect container streams, anti-slop rules, LUT parity, and LUFS compliance.</div>
          )}
        </div>
      </div>

      {/* Right: Multi-Format Delivery & FilmCraft Desktop NLE Bridge */}
      <div className="card" style={{ marginBottom: 0, display: "flex", flexDirection: "column", justifyContent: "space-between", gap: 12 }}>
        <div>
          <strong style={{ fontSize: 13, display: "flex", alignItems: "center", gap: 8, marginBottom: 10 }}>
            <Sliders size={15} color="#8b5cf6" /> MASTER DELIVER &amp; NLE EXPORT
          </strong>
          <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr 1fr", gap: 10, marginBottom: 12 }}>
            <div>
              <div style={{ fontSize: 10, color: "#94a3b8", marginBottom: 4 }}>CONTAINER / CODEC</div>
              <select className="select" value={exportFormat} onChange={(e) => onChangeExportFormat(e.target.value)}>
                <option value="mp4-h264">MP4 (H.264 NVENC)</option>
                <option value="mp4-h265">MP4 (H.265 / HEVC)</option>
                <option value="webm">WebM (VP9)</option>
                <option value="gif">Animated GIF</option>
                <option value="png-sequence">PNG Frame Sequence</option>
              </select>
            </div>
            <div>
              <div style={{ fontSize: 10, color: "#94a3b8", marginBottom: 4 }}>EXPORT RESOLUTION</div>
              <select className="select" value={resolution} onChange={(e) => onChangeResolution(e.target.value)}>
                <option value="720p">720p HD</option>
                <option value="1080p">1080p Full HD</option>
                <option value="1440p">1440p QHD</option>
                <option value="4k">4K UHD (3840x2160)</option>
              </select>
            </div>
            <div>
              <div style={{ fontSize: 10, color: "#94a3b8", marginBottom: 4 }}>FRAME RATE</div>
              <select className="select" value={fps} onChange={(e) => onChangeFps(Number(e.target.value) as 24 | 30 | 60)}>
                <option value={24}>24 FPS Cinema</option>
                <option value={30}>30 FPS Web</option>
                <option value={60}>60 FPS Smooth</option>
              </select>
            </div>
          </div>

          <div style={{ padding: 12, borderRadius: 10, background: "#080b13", border: "1px solid rgba(56,189,248,0.22)", fontSize: 11.5, color: "#cbd5e1", lineHeight: 1.5 }}>
            <div><b>Direct Timeline Export</b> preserves EVERY post-generation edit made in VersaPyx Studio or via Antigravity MCP:</div>
            <ul style={{ margin: "6px 0 0 18px", padding: 0, color: "#94a3b8" }}>
              <li>Razor splits, trim in/out points, and rate-stretched clip speeds</li>
              <li>Color LUTs, Exposure/Temperature/Saturation sliders, and 3D VFX</li>
              <li>Manual titles, lower thirds, edited word captions, and audio track faders</li>
              <li>Generates interoperable <code>.fcproj</code> project compatible with <code>filmcraft.exe</code></li>
            </ul>
          </div>
        </div>

        <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
          <button className="btn btn-primary" style={{ padding: "11px 16px", fontSize: 13 }} disabled={!projectId} onClick={onExportEdited}>
            <Sparkles size={15} /> Render &amp; Export Edited Master Video
          </button>
          <div style={{ display: "flex", gap: 8 }}>
            <button className="btn" style={{ flex: 1 }} disabled={!projectId} onClick={onOpenDesktop}>
              <MonitorPlay size={14} /> Open .fcproj in FilmCraft.exe
            </button>
            {outputPath && (
              <a
                className="btn"
                style={{ flex: 1, textDecoration: "none", borderColor: "rgba(16,185,129,0.5)", color: "#6ee7b7" }}
                href={`/api/download?path=${encodeURIComponent(outputPath)}`}
              >
                <Download size={14} /> Download Export
              </a>
            )}
          </div>
          {outputPath && (
            <div style={{ fontSize: 10.5, color: "#34d399", display: "flex", alignItems: "center", gap: 6 }}>
              <CheckCircle2 size={13} /> Last Master: <code>{outputPath.split(/[\\/]/).pop()}</code>
            </div>
          )}
        </div>
      </div>

      {/* Postiz Multi-Channel Social Publishing & Scheduler */}
      <div className="card" style={{ marginBottom: 0, gridColumn: "1 / -1", display: "flex", flexDirection: "column", gap: 10 }}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 8 }}>
          <strong style={{ fontSize: 13, display: "flex", alignItems: "center", gap: 8 }}>
            <Send size={14} color="#38bdf8" /> POSTIZ SOCIAL PUBLISH &amp; SCHEDULER
          </strong>
          <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
            <span style={{ fontSize: 11, color: postizStatus?.api_key_configured ? "#4cc38a" : "#94a3b8" }}>
              {postizStatus?.api_key_configured ? `Connected (${postizStatus.base_url})` : "Offline Bundle Mode (or connect Postiz API Key)"}
            </span>
            <button className="btn btn-icon" onClick={() => setShowPostizConfig((v) => !v)}>
              <Settings size={12} /> Configure Postiz
            </button>
          </div>
        </div>

        {showPostizConfig && (
          <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr auto", gap: 8, padding: 10, borderRadius: 8, background: "#141415", border: "1px solid rgba(237,237,237,0.08)" }}>
            <input className="input" value={postizUrl} onChange={(e) => setPostizUrl(e.target.value)} placeholder="https://api.postiz.com or http://localhost:4007/api" />
            <input className="input" type="password" value={postizKey} onChange={(e) => setPostizKey(e.target.value)} placeholder="Postiz API key (POSTIZ_API_KEY)" />
            <button
              className="btn btn-primary"
              onClick={async () => {
                const updated = await savePostizConfig(postizUrl, postizKey);
                setPostizStatus(updated);
                setPostMsg(`Saved Postiz endpoint (${updated.base_url})`);
                setShowPostizConfig(false);
                reloadPostiz();
              }}
            >
              Save Connection
            </button>
          </div>
        )}

        <div style={{ display: "grid", gridTemplateColumns: "1.4fr 1fr", gap: 12 }}>
          <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
            <textarea
              className="input"
              rows={2}
              value={postCaption}
              onChange={(e) => setPostCaption(e.target.value)}
              placeholder="Write social caption & hashtags for YouTube / Instagram / TikTok / X..."
              style={{ resize: "vertical" }}
            />
            <div style={{ display: "flex", gap: 6, flexWrap: "wrap", alignItems: "center" }}>
              {postizChannels.length > 0
                ? postizChannels.map((ch: any) => {
                    const active = selectedChannelIds.includes(ch.id);
                    return (
                      <button
                        key={ch.id}
                        type="button"
                        className={`btn btn-icon ${active ? "btn-primary" : ""}`}
                        onClick={() =>
                          setSelectedChannelIds((prev) =>
                            prev.includes(ch.id) ? prev.filter((x) => x !== ch.id) : [...prev, ch.id]
                          )
                        }
                      >
                        {ch.name} ({ch.identifier})
                      </button>
                    );
                  })
                : ["youtube", "instagram", "tiktok", "x", "linkedin", "threads", "bluesky"].map((prov) => {
                    const active = selectedProviders.includes(prov);
                    return (
                      <button
                        key={prov}
                        type="button"
                        className={`btn btn-icon ${active ? "btn-primary" : ""}`}
                        onClick={() =>
                          setSelectedProviders((prev) =>
                            prev.includes(prov) ? (prev.length > 1 ? prev.filter((p) => p !== prov) : prev) : [...prev, prov]
                          )
                        }
                      >
                        {prov}
                      </button>
                    );
                  })}
            </div>
          </div>

          <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
            <div style={{ display: "grid", gridTemplateColumns: "130px 1fr", gap: 8 }}>
              <select className="select" value={postType} onChange={(e) => setPostType(e.target.value as "draft" | "schedule" | "now")}>
                <option value="draft">Save Draft</option>
                <option value="schedule">Schedule Slot</option>
                <option value="now">Publish Now</option>
              </select>
              <input
                className="input"
                type="datetime-local"
                disabled={postType !== "schedule"}
                value={scheduledAt}
                onChange={(e) => setScheduledAt(e.target.value)}
              />
            </div>
            <button
              className="btn btn-primary"
              disabled={!postCaption.trim()}
              onClick={async () => {
                try {
                  const res = await publishPostizPost({
                    content: postCaption,
                    media_paths: outputPath ? [outputPath] : [],
                    integration_ids: selectedChannelIds.length > 0 ? selectedChannelIds : undefined,
                    provider_types: selectedProviders,
                    publish_type: postType,
                    scheduled_at: scheduledAt ? new Date(scheduledAt).toISOString() : undefined,
                    title: projectId || "VersaPyx Video",
                  });
                  setPostMsg(
                    res.mode === "live"
                      ? `Published via Postiz API (${postType})`
                      : `Saved offline Postiz DTO bundle (${res.bundle_path?.split(/[\\/]/).pop() || "ready"})`
                  );
                  reloadPostiz();
                } catch (err) {
                  setPostMsg(`Postiz publish failed: ${String(err)}`);
                }
              }}
            >
              <Calendar size={13} /> {outputPath ? "Send Master Video to Postiz" : "Create Postiz Social Bundle"}
            </button>
            {postMsg && <div style={{ fontSize: 11, color: "#4cc38a" }}>{postMsg}</div>}
            {recentBundles.length > 0 && (
              <div style={{ fontSize: 10.5, color: "#94a3b8" }}>
                Queued offline bundles: {recentBundles.length} (outputs/postiz_drafts)
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};
