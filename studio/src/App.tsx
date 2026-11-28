import React, { useEffect, useMemo, useRef, useState } from "react";
import { Player, PlayerRef } from "@remotion/player";
import {
  Clapperboard,
  Download,
  Film,
  History,
  Layers,
  MonitorPlay,
  Music,
  RefreshCw,
  RotateCcw,
  Sparkles,
  Square,
  Upload,
  Wand2,
} from "lucide-react";
import { FilmCraftMaster } from "@compositions/FilmCraftMaster";
import { TimelineProps } from "@compositions/types";
import {
  ColorPreset,
  EditingPreset,
  HardwareInfo,
  MediaAsset,
  cancelJob,
  fetchHealth,
  fetchJob,
  fetchMedia,
  fetchPresets,
  fetchProjectTimeline,
  fetchProjects,
  openInDesktop,
  previewPlan,
  repurposeMedia,
  retryJob,
  searchOpenverse,
  searchSemanticMedia,
  startRenderJob,
  synthesizeVoice,
  uploadFiles,
} from "./api";
import { BeforeAfterPreview } from "./components/BeforeAfterPreview";
import { TimelineDock } from "./components/TimelineDock";
import { TweakpanePanel, VisualAdjustments } from "./components/TweakpanePanel";

export default function App() {
  const [hardware, setHardware] = useState<HardwareInfo | null>(null);
  const [presets, setPresets] = useState<EditingPreset[]>([]);
  const [styleProfiles30, setStyleProfiles30] = useState<any[]>([]);
  const [colorPresets, setColorPresets] = useState<ColorPreset[]>([]);
  const [assets, setAssets] = useState<MediaAsset[]>([]);
  const [mediaQuery, setMediaQuery] = useState("");
  const [projects, setProjects] = useState<any[]>([]);

  const [prompt, setPrompt] = useState(
    "Create a cinematic 30-second hackathon aftermovie using these raw videos and images. Start with an impactful opening, introduce the event venue, show builders collaborating, synchronize transitions with energetic background music, add premium motion typography, highlight winners, and finish with an animated VersaPyx Studio logo."
  );
  const [selectedPreset, setSelectedPreset] = useState("hackathon-aftermovie");
  const [aspectRatio, setAspectRatio] = useState<"16:9" | "9:16" | "1:1">("16:9");
  const [resolution, setResolution] = useState("1080p");
  const [fps, setFps] = useState<24 | 30 | 60>(30);
  const [durationSec, setDurationSec] = useState(30);
  const [colorPreset, setColorPreset] = useState("high-contrast-event-recap");
  const [language, setLanguage] = useState("en");
  const [exportFormat, setExportFormat] = useState("mp4-h264");
  const [scriptText, setScriptText] = useState("");
  const [voiceoverPath, setVoiceoverPath] = useState<string | null>(null);
  const [musicPath, setMusicPath] = useState<string | null>(null);

  const [openverseQuery, setOpenverseQuery] = useState("energetic electronic synth");
  const [openverseTracks, setOpenverseTracks] = useState<any[]>([]);
  const [previewMode, setPreviewMode] = useState<"player" | "compare">("player");
  const [rightTab, setRightTab] = useState<"controls" | "tweakpane" | "history">("controls");
  const [dragOver, setDragOver] = useState(false);

  const [visualAdj, setVisualAdj] = useState<VisualAdjustments>({
    bloom: 0.28,
    grain: 0.05,
    vignette: 0.22,
    enable3DVfx: true,
    captionScale: 1.0,
    exposureBoost: 0.0,
  });

  const [plan, setPlan] = useState<any>(null);
  const [activeTimeline, setActiveTimeline] = useState<TimelineProps | null>(null);
  const [selectedClipId, setSelectedClipId] = useState<string | null>(null);
  const [currentSec, setCurrentSec] = useState(0);

  const [activeJobId, setActiveJobId] = useState<string | null>(null);
  const [jobState, setJobState] = useState<any>(null);
  const [desktopMsg, setDesktopMsg] = useState<string>("");

  const playerRef = useRef<PlayerRef | null>(null);
  const fileInputRef = useRef<HTMLInputElement | null>(null);
  const voInputRef = useRef<HTMLInputElement | null>(null);

  const refreshAll = async () => {
    await Promise.all([
      fetchHealth().then((h) => setHardware(h.hardware)).catch(console.error),
      fetchPresets()
        .then((p) => {
          setPresets(p.editing_presets);
          setStyleProfiles30(p.style_profiles_30 || []);
          setColorPresets(p.color_presets);
        })
        .catch(console.error),
      fetchProjects().then((pr) => setProjects(pr.projects || [])).catch(console.error),
      fetchMedia().then((m) => setAssets(m.assets)).catch(console.error),
    ]);
  };

  useEffect(() => {
    refreshAll().catch(console.error);
  }, []);

  // Build live storyboard preview whenever prompt / preset / assets change
  useEffect(() => {
    const timer = setTimeout(() => {
      previewPlan({
        prompt,
        preset_id: selectedPreset,
        aspect_ratio: aspectRatio,
        resolution,
        fps,
        duration_sec: durationSec,
        color_preset: colorPreset,
      })
        .then((res) => {
          if (res.plan) setPlan(res.plan);
        })
        .catch(() => {});
    }, 350);
    return () => clearTimeout(timer);
  }, [prompt, selectedPreset, aspectRatio, resolution, fps, durationSec, colorPreset, assets.length]);

  // Poll active render job
  useEffect(() => {
    if (!activeJobId) return;
    const iv = setInterval(async () => {
      try {
        const j = await fetchJob(activeJobId);
        setJobState(j);
        if (["completed", "failed", "cancelled"].includes(j.status)) {
          clearInterval(iv);
          if (j.status === "completed") {
            const pr = await fetchProjects();
            setProjects(pr.projects || []);
            if (j.result?.project_id) {
              const tl = await fetchProjectTimeline(j.result.project_id);
              setActiveTimeline(tl);
            }
          }
        }
      } catch {
        clearInterval(iv);
      }
    }, 900);
    return () => clearInterval(iv);
  }, [activeJobId]);

  const currentPresetObj = useMemo(
    () => presets.find((p) => p.id === selectedPreset) || presets[0],
    [presets, selectedPreset]
  );

  const previewProps: TimelineProps = useMemo(() => {
    if (activeTimeline) {
      return {
        ...activeTimeline,
        enable3DVfx: visualAdj.enable3DVfx,
        vfx_global: {
          ...(activeTimeline.vfx_global || {}),
          bloom: visualAdj.bloom,
          grain: visualAdj.grain,
          vignette: visualAdj.vignette,
        },
      };
    }
    const w = aspectRatio === "9:16" ? 1080 : aspectRatio === "1:1" ? 1080 : 1920;
    const h = aspectRatio === "9:16" ? 1920 : aspectRatio === "1:1" ? 1080 : 1080;
    const assetLookup = new Map(assets.map((a) => [a.asset_id, a]));
    const scenes = plan?.scenes || [];
    return {
      project_id: plan?.project_id || "live_preview",
      width: w,
      height: h,
      fps,
      duration_sec: plan?.target_duration_sec || durationSec,
      aspect_ratio: aspectRatio,
      preset_id: selectedPreset,
      color_preset: colorPreset,
      palette: plan?.palette || currentPresetObj?.palette || {
        primary: "#FF5E1A",
        secondary: "#38BDF8",
        accent: "#FFD60A",
        background: "#090D16",
        textPrimary: "#F8FAFC",
      },
      typography: plan?.typography || currentPresetObj?.typography || {},
      brand_name: plan?.brand_name || "VersaPyx Studio",
      logo_path: assets.find((a) => a.kind === "logo")?.preview_url || null,
      enable3DVfx: visualAdj.enable3DVfx,
      vfx_global: {
        particles: "embers",
        bloom: visualAdj.bloom,
        grain: visualAdj.grain,
        vignette: visualAdj.vignette,
      },
      captions: [],
      clips: scenes.map((s: any, i: number) => {
        const matched = assetLookup.get(s.asset_id);
        return {
          clip_id: `clip_${i + 1}`,
          scene_id: s.scene_id,
          track: "V1",
          asset_path: matched?.preview_url || null,
          preview_url: matched?.preview_url || undefined,
          asset_kind: s.asset_kind || "synthetic",
          start_sec: s.start_sec,
          duration_sec: s.duration_sec,
          source_in_sec: s.source_in_sec || 0,
          source_out_sec: s.source_out_sec || s.duration_sec,
          speed: s.speed || 1,
          camera_motion: s.camera_motion || "ken-burns-in",
          transition_in: s.transition_in || "cross-dissolve",
          transition_frames: 10,
          color_grade: {},
          motion_overlay: {
            role: s.role,
            title: s.title_text,
            subtitle: s.subtitle_text,
            lowerThirdTitle: s.lower_third_title,
            lowerThirdSubtitle: s.lower_third_subtitle,
          },
          vfx: {},
          sfx_cue: s.sfx_cue || "none",
        };
      }),
    };
  }, [activeTimeline, plan, assets, aspectRatio, fps, durationSec, selectedPreset, colorPreset, currentPresetObj, visualAdj]);

  const handleUpload = async (files: FileList | null, category = "auto") => {
    if (!files || files.length === 0) return;
    const res = await uploadFiles(files, category);
    if (category === "audio" && res.uploaded?.[0]) {
      setVoiceoverPath(res.uploaded[0].path);
    }
    const m = await fetchMedia();
    setAssets(m.assets);
  };

  const handleRender = async () => {
    setActiveTimeline(null);
    const { job_id } = await startRenderJob({
      prompt,
      preset_id: selectedPreset,
      aspect_ratio: aspectRatio,
      resolution,
      fps,
      duration_sec: durationSec,
      language,
      color_preset: colorPreset,
      music_path: musicPath,
      voiceover_path: voiceoverPath,
      script_text: scriptText || null,
      export_format: exportFormat,
      use_remotion: true,
      use_openverse: true,
    });
    setActiveJobId(job_id);
    setJobState({ job_id, status: "queued", progress: 2, message: "Starting VersaPyx Studio Pipeline..." });
  };

  const handleLoadProject = async (proj: any) => {
    setPrompt(proj.prompt || prompt);
    setSelectedPreset(proj.preset_id || selectedPreset);
    setAspectRatio(proj.aspect_ratio || "16:9");
    setResolution(proj.resolution || "1080p");
    setFps(proj.fps || 30);
    setDurationSec(proj.duration_sec || 30);
    try {
      const tl = await fetchProjectTimeline(proj.project_id);
      setActiveTimeline(tl);
    } catch {}
    setJobState({ job_id: proj.project_id, status: "completed", progress: 100, message: "Loaded project", result: proj });
  };

  const firstVisual = assets.find((a) => a.kind === "image" || a.kind === "video");

  return (
    <div className="studio-shell">
      {/* Top Bar */}
      <header className="topbar">
        <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
          <div
            style={{
              width: 30,
              height: 30,
              borderRadius: 8,
              background: "linear-gradient(135deg, #ff5e1a, #38bdf8)",
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
            }}
          >
            <Clapperboard size={17} color="#fff" />
          </div>
          <div>
            <div style={{ fontWeight: 800, fontSize: 14, letterSpacing: "-0.02em" }}>
              VERSAPYX <span style={{ color: "#38bdf8", fontWeight: 600 }}>STUDIO</span>
            </div>
            <div style={{ fontSize: 10, color: "#94a3b8" }}>
              {hardware
                ? `${hardware.gpu_name || "CPU Mode"} · ${hardware.preferred_video_encoder} · ${hardware.ram_total_gb} GB RAM`
                : "Connecting to engine..."}
            </div>
          </div>
        </div>

        <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
          <button
            className="btn"
            onClick={() => setPreviewMode(previewMode === "player" ? "compare" : "player")}
          >
            <Layers size={14} />
            {previewMode === "player" ? "Before / After" : "Live Timeline Preview"}
          </button>

          {jobState?.result?.project_id && (
            <button
              className="btn"
              onClick={async () => {
                const res = await openInDesktop(jobState.result.project_id);
                setDesktopMsg(res.launched ? "Opened in Desktop NLE" : res.error || "Ready");
              }}
            >
              <MonitorPlay size={14} /> Open Desktop NLE
            </button>
          )}

          {jobState?.result?.output_path && (
            <a
              className="btn"
              href={`/api/download?path=${encodeURIComponent(jobState.result.output_path)}`}
              style={{ textDecoration: "none", borderColor: "rgba(16,185,129,0.5)", color: "#6ee7b7" }}
            >
              <Download size={14} /> Download Export
            </a>
          )}

          {jobState && ["queued", "running"].includes(jobState.status) ? (
            <button className="btn" onClick={() => cancelJob(jobState.job_id)}>
              <Square size={14} color="#ef4444" /> Cancel ({jobState.progress}%)
            </button>
          ) : jobState?.status === "failed" ? (
            <button
              className="btn btn-primary"
              onClick={async () => {
                const { job_id } = await retryJob(jobState.job_id);
                setActiveJobId(job_id);
              }}
            >
              <RotateCcw size={14} /> Retry Render
            </button>
          ) : (
            <button className="btn btn-primary" onClick={handleRender}>
              <Sparkles size={14} /> Render Autonomous Cut
            </button>
          )}
        </div>
      </header>

      {/* Main 3-Pane Workspace */}
      <div className="workspace-grid">
        {/* Left: Media Bin & Drag-Drop */}
        <aside
          className="panel"
          onDragOver={(e) => {
            e.preventDefault();
            setDragOver(true);
          }}
          onDragLeave={() => setDragOver(false)}
          onDrop={(e) => {
            e.preventDefault();
            setDragOver(false);
            handleUpload(e.dataTransfer.files);
          }}
        >
          <div
            style={{
              padding: "10px 12px",
              borderBottom: "1px solid rgba(148,163,184,0.12)",
              display: "flex",
              justifyContent: "space-between",
              alignItems: "center",
            }}
          >
            <strong style={{ fontSize: 12 }}>MEDIA BIN ({assets.length})</strong>
            <div style={{ display: "flex", gap: 6 }}>
              <button className="btn" style={{ padding: "4px 8px" }} onClick={() => fileInputRef.current?.click()}>
                <Upload size={12} /> Add
              </button>
              <button className="btn" style={{ padding: "4px 8px" }} onClick={refreshAll}>
                <RefreshCw size={12} />
              </button>
            </div>
            <input
              ref={fileInputRef}
              type="file"
              multiple
              hidden
              onChange={(e) => handleUpload(e.target.files)}
            />
          </div>

          <div className="panel-scroll">
            <div
              style={{
                border: `1.5px dashed ${dragOver ? "#38bdf8" : "rgba(148,163,184,0.28)"}`,
                borderRadius: 10,
                padding: 12,
                textAlign: "center",
                fontSize: 11,
                color: "#94a3b8",
                marginBottom: 8,
                background: dragOver ? "rgba(56,189,248,0.08)" : "transparent",
              }}
            >
              Drop videos, images, logos, or audio here (or place in <code>Raw Clips/</code> &amp; <code>Raw Images/</code>)
            </div>

            <div style={{ display: "flex", gap: 6, marginBottom: 10 }}>
              <input
                className="input"
                placeholder="Semantic search (e.g. coding, stage)..."
                value={mediaQuery}
                onChange={(e) => setMediaQuery(e.target.value)}
              />
              <button
                className="btn"
                onClick={async () => {
                  if (!mediaQuery.trim()) {
                    const m = await fetchMedia();
                    setAssets(m.assets);
                    return;
                  }
                  const res = await searchSemanticMedia(mediaQuery);
                  if (res.results) {
                    const ids = new Set(res.results.map((r: any) => r.asset_id));
                    const m = await fetchMedia();
                    setAssets(m.assets.filter((a) => ids.has(a.asset_id)));
                  }
                }}
              >
                Find
              </button>
            </div>

            {assets.map((a) => (
              <div key={a.asset_id} className="card" style={{ display: "flex", gap: 10, alignItems: "center" }}>
                <div
                  style={{
                    width: 48,
                    height: 38,
                    borderRadius: 6,
                    overflow: "hidden",
                    background: "#090d16",
                    flexShrink: 0,
                    display: "flex",
                    alignItems: "center",
                    justifyContent: "center",
                  }}
                >
                  {a.preview_url && a.kind === "image" ? (
                    <img src={a.preview_url} alt={a.filename} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
                  ) : (
                    <Film size={16} color="#38bdf8" />
                  )}
                </div>
                <div style={{ minWidth: 0, flex: 1 }}>
                  <div style={{ fontSize: 11, fontWeight: 600, whiteSpace: "nowrap", overflow: "hidden", textOverflow: "ellipsis" }}>
                    {a.filename}
                  </div>
                  <div style={{ fontSize: 10, color: "#94a3b8" }}>
                    {a.kind} · {a.width}x{a.height} · Q {(a.quality_score * 100).toFixed(0)}%
                  </div>
                </div>
              </div>
            ))}
          </div>
        </aside>

        {/* Center: Prompt Bar + Program Monitor */}
        <main style={{ display: "flex", flexDirection: "column", minHeight: 0, padding: 12, gap: 10 }}>
          <div className="card" style={{ marginBottom: 0 }}>
            <div style={{ display: "flex", alignItems: "center", gap: 8, marginBottom: 6 }}>
              <Wand2 size={14} color="#ff5e1a" />
              <strong style={{ fontSize: 12 }}>AI EDITING DIRECTOR PROMPT</strong>
              {desktopMsg && <span style={{ marginLeft: "auto", fontSize: 11, color: "#38bdf8" }}>{desktopMsg}</span>}
            </div>
            <textarea
              className="textarea"
              rows={2}
              value={prompt}
              onChange={(e) => setPrompt(e.target.value)}
              placeholder="Describe the video you want VersaPyx Studio to cut, color, score, and animate..."
            />
          </div>

          {jobState && (
            <div
              className="card"
              style={{
                marginBottom: 0,
                padding: "8px 12px",
                display: "flex",
                alignItems: "center",
                gap: 12,
                borderColor:
                  jobState.status === "completed"
                    ? "rgba(16,185,129,0.4)"
                    : jobState.status === "failed"
                    ? "rgba(239,68,68,0.5)"
                    : "rgba(56,189,248,0.4)",
              }}
            >
              <div style={{ flex: 1 }}>
                <div style={{ fontSize: 11, fontWeight: 600, marginBottom: 4 }}>
                  [{jobState.status.toUpperCase()}] {jobState.message}
                </div>
                <div style={{ height: 5, background: "#090d16", borderRadius: 99, overflow: "hidden" }}>
                  <div
                    style={{
                      width: `${jobState.progress || 0}%`,
                      height: "100%",
                      background: jobState.status === "failed" ? "#ef4444" : "linear-gradient(90deg, #ff5e1a, #38bdf8)",
                      transition: "width 250ms ease",
                    }}
                  />
                </div>
              </div>
              {jobState.result?.qa && (
                <span style={{ fontSize: 11, color: jobState.result.qa.passed ? "#34d399" : "#fbbf24" }}>
                  QA {jobState.result.qa.passed ? "PASS" : "WARN"} · {jobState.result.qa.duration_sec}s
                </span>
              )}
            </div>
          )}

          {/* Program Monitor */}
          <div
            style={{
              flex: 1,
              minHeight: 0,
              background: "#05070b",
              borderRadius: 12,
              border: "1px solid rgba(148,163,184,0.16)",
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              padding: 10,
              overflow: "hidden",
            }}
          >
            {previewMode === "compare" ? (
              <BeforeAfterPreview
                rawUrl={firstVisual?.preview_url}
                renderedUrl={jobState?.result?.output_url}
                isVideoRaw={firstVisual?.kind === "video"}
              />
            ) : (
              <Player
                ref={playerRef}
                component={FilmCraftMaster}
                inputProps={previewProps}
                durationInFrames={Math.max(30, Math.round(previewProps.duration_sec * previewProps.fps))}
                fps={previewProps.fps}
                compositionWidth={previewProps.width}
                compositionHeight={previewProps.height}
                controls
                style={{
                  maxHeight: "100%",
                  maxWidth: "100%",
                  aspectRatio: `${previewProps.width} / ${previewProps.height}`,
                }}
              />
            )}
          </div>
        </main>

        {/* Right: Inspector / Tweakpane / History */}
        <aside className="panel panel-right">
          <div style={{ display: "flex", borderBottom: "1px solid rgba(148,163,184,0.12)" }}>
            {[
              ["controls", "Edit Spec"],
              ["tweakpane", "Tweakpane"],
              ["history", "History"],
            ].map(([id, label]) => (
              <button
                key={id}
                onClick={() => setRightTab(id as any)}
                style={{
                  flex: 1,
                  padding: "10px 6px",
                  border: "none",
                  background: rightTab === id ? "#141a26" : "transparent",
                  color: rightTab === id ? "#38bdf8" : "#94a3b8",
                  fontWeight: 700,
                  fontSize: 11,
                  cursor: "pointer",
                  borderBottom: rightTab === id ? "2px solid #38bdf8" : "2px solid transparent",
                }}
              >
                {label}
              </button>
            ))}
          </div>

          <div className="panel-scroll">
            {rightTab === "controls" && (
              <>
                <div className="card">
                  <Label>Editing Presets (20) &amp; Style Profiles 2.0 ({styleProfiles30.length})</Label>
                  <select
                    className="select"
                    value={selectedPreset}
                    onChange={(e) => {
                      const pid = e.target.value;
                      setSelectedPreset(pid);
                      const p = presets.find((x) => x.id === pid);
                      if (p) {
                        setAspectRatio(p.defaultAspectRatio);
                        setFps(p.defaultFps);
                        setDurationSec(p.targetDurationSec);
                        setColorPreset(p.colorGrading.presetId);
                      } else {
                        const s = styleProfiles30.find((x) => x.id === pid);
                        if (s) {
                          setAspectRatio(s.platformRequirements?.aspect || "16:9");
                          setFps(s.platformRequirements?.fps || 30);
                          if (s.colorPreset) setColorPreset(s.colorPreset);
                        }
                      }
                    }}
                  >
                    <optgroup label="20 Core Production Presets">
                      {presets.map((p) => (
                        <option key={p.id} value={p.id}>
                          {p.name} ({p.category})
                        </option>
                      ))}
                    </optgroup>
                    {styleProfiles30.length > 0 && (
                      <optgroup label="30 Editorial Style Profiles (2.0)">
                        {styleProfiles30.map((s) => (
                          <option key={s.id} value={s.id}>
                            {s.name} ({s.category})
                          </option>
                        ))}
                      </optgroup>
                    )}
                  </select>
                </div>

                <div className="card" style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 8 }}>
                  <div>
                    <Label>Aspect Ratio</Label>
                    <select className="select" value={aspectRatio} onChange={(e) => setAspectRatio(e.target.value as any)}>
                      <option value="16:9">16:9 Landscape</option>
                      <option value="9:16">9:16 Vertical</option>
                      <option value="1:1">1:1 Square</option>
                    </select>
                  </div>
                  <div>
                    <Label>Resolution</Label>
                    <select className="select" value={resolution} onChange={(e) => setResolution(e.target.value)}>
                      <option value="720p">720p HD</option>
                      <option value="1080p">1080p FHD</option>
                      <option value="1440p">1440p QHD</option>
                      <option value="4k">4K UHD</option>
                    </select>
                  </div>
                  <div>
                    <Label>Frame Rate</Label>
                    <select className="select" value={fps} onChange={(e) => setFps(Number(e.target.value) as any)}>
                      <option value={24}>24 FPS</option>
                      <option value={30}>30 FPS</option>
                      <option value={60}>60 FPS</option>
                    </select>
                  </div>
                  <div>
                    <Label>Duration (sec)</Label>
                    <input
                      className="input"
                      type="number"
                      min={6}
                      max={180}
                      value={durationSec}
                      onChange={(e) => setDurationSec(Number(e.target.value))}
                    />
                  </div>
                </div>

                <div className="card">
                  <Label>Color Grading LUT (8 Looks)</Label>
                  <select className="select" value={colorPreset} onChange={(e) => setColorPreset(e.target.value)}>
                    {colorPresets.map((c) => (
                      <option key={c.id} value={c.id}>
                        {c.name}
                      </option>
                    ))}
                  </select>
                </div>

                <div className="card">
                  <Label>Captions Language &amp; Script</Label>
                  <select className="select" value={language} onChange={(e) => setLanguage(e.target.value)} style={{ marginBottom: 8 }}>
                    <option value="en">English (WhisperX)</option>
                    <option value="hi">Hindi (WhisperX)</option>
                    <option value="hinglish">Hinglish (Mixed)</option>
                  </select>
                  <textarea
                    className="textarea"
                    rows={2}
                    placeholder="Optional caption script or voiceover transcript..."
                    value={scriptText}
                    onChange={(e) => setScriptText(e.target.value)}
                  />
                  <div style={{ display: "flex", gap: 6, marginTop: 8 }}>
                    <button className="btn" style={{ flex: 1 }} onClick={() => voInputRef.current?.click()}>
                      <Upload size={12} /> {voiceoverPath ? "Voiceover Ready" : "Upload VO"}
                    </button>
                    <button
                      className="btn"
                      style={{ flex: 1 }}
                      disabled={!scriptText.trim()}
                      onClick={async () => {
                        const voicePreset =
                          language === "hi"
                            ? "hindi-narrator"
                            : language === "hinglish"
                            ? "hinglish-narrator"
                            : "documentary-narrator";
                        const res = await synthesizeVoice(scriptText, voicePreset, language);
                        if (res.master_wav) {
                          setVoiceoverPath(res.master_wav);
                          setDesktopMsg(`AI VO ready (${res.total_duration_sec}s)`);
                        }
                      }}
                    >
                      <Sparkles size={12} /> AI Voice
                    </button>
                    <input ref={voInputRef} type="file" accept="audio/*" hidden onChange={(e) => handleUpload(e.target.files, "audio")} />
                  </div>
                </div>

                <div className="card">
                  <Label>Music (Openverse CC Search or Auto-Score)</Label>
                  <div style={{ display: "flex", gap: 6 }}>
                    <input
                      className="input"
                      value={openverseQuery}
                      onChange={(e) => setOpenverseQuery(e.target.value)}
                    />
                    <button
                      className="btn"
                      onClick={async () => {
                        const r = await searchOpenverse(openverseQuery);
                        setOpenverseTracks(r.results || []);
                      }}
                    >
                      <Music size={12} /> Find
                    </button>
                  </div>
                  {openverseTracks.slice(0, 3).map((t: any, i: number) => (
                    <div
                      key={t.id || i}
                      onClick={() => setMusicPath(t.url || null)}
                      style={{
                        marginTop: 6,
                        padding: 6,
                        borderRadius: 6,
                        background: "#0a0d14",
                        fontSize: 10,
                        cursor: "pointer",
                        border: "1px solid rgba(148,163,184,0.14)",
                      }}
                    >
                      <strong>{t.title}</strong> · {t.license} ({t.creator})
                    </div>
                  ))}
                </div>

                <div className="card">
                  <Label>Export Format</Label>
                  <select className="select" value={exportFormat} onChange={(e) => setExportFormat(e.target.value)}>
                    <option value="mp4-h264">MP4 (H.264)</option>
                    <option value="mp4-h265">MP4 (H.265 / HEVC)</option>
                    <option value="webm">WebM (VP9)</option>
                    <option value="gif">Animated GIF</option>
                    <option value="png-sequence">PNG Image Sequence</option>
                  </select>
                  {jobState?.result?.output_path && (
                    <div style={{ display: "flex", gap: 6, marginTop: 8 }}>
                      <button
                        className="btn"
                        style={{ flex: 1 }}
                        onClick={async () => {
                          const r = await repurposeMedia(jobState.result.output_path, "reels");
                          setDesktopMsg(`Repurposed 9:16 Reels: ${r.output_path}`);
                        }}
                      >
                        Repurpose 9:16
                      </button>
                      <button
                        className="btn"
                        style={{ flex: 1 }}
                        onClick={async () => {
                          const r = await repurposeMedia(jobState.result.output_path, "square");
                          setDesktopMsg(`Repurposed 1:1 Square: ${r.output_path}`);
                        }}
                      >
                        Repurpose 1:1
                      </button>
                    </div>
                  )}
                </div>
              </>
            )}

            {rightTab === "tweakpane" && (
              <div className="card">
                <TweakpanePanel value={visualAdj} onChange={setVisualAdj} />
              </div>
            )}

            {rightTab === "history" && (
              <div>
                {projects.length === 0 ? (
                  <div style={{ fontSize: 12, color: "#94a3b8", padding: 12 }}>No rendered projects yet.</div>
                ) : (
                  projects.map((p) => (
                    <div key={p.project_id} className="card">
                      <div style={{ display: "flex", justifyContent: "space-between", fontSize: 11, fontWeight: 700 }}>
                        <span>{p.preset_id}</span>
                        <span style={{ color: "#38bdf8" }}>{p.aspect_ratio}</span>
                      </div>
                      <div style={{ fontSize: 10, color: "#94a3b8", margin: "4px 0 8px" }}>
                        {(p.prompt || "").slice(0, 80)}...
                      </div>
                      <div style={{ display: "flex", gap: 6 }}>
                        <button className="btn" style={{ flex: 1 }} onClick={() => handleLoadProject(p)}>
                          <History size={12} /> Re-edit
                        </button>
                        {p.output_path && (
                          <a
                            className="btn"
                            href={`/api/download?path=${encodeURIComponent(p.output_path)}`}
                            style={{ textDecoration: "none" }}
                          >
                            <Download size={12} />
                          </a>
                        )}
                      </div>
                    </div>
                  ))
                )}
              </div>
            )}
          </div>
        </aside>
      </div>

      {/* Bottom Interactive Multi-Track Timeline */}
      <TimelineDock
        clips={previewProps.clips}
        durationSec={previewProps.duration_sec}
        currentSec={currentSec}
        fps={previewProps.fps}
        selectedClipId={selectedClipId}
        onSelectClip={setSelectedClipId}
        onSeek={(sec) => {
          setCurrentSec(sec);
          playerRef.current?.seekTo(Math.round(sec * previewProps.fps));
        }}
        hasMusic={Boolean(musicPath || activeTimeline?.music_path)}
        hasCaptions={Boolean(previewProps.captions?.length)}
        vfxEnabled={visualAdj.enable3DVfx}
      />
    </div>
  );
}

const Label: React.FC<{ children: React.ReactNode }> = ({ children }) => (
  <div style={{ fontSize: 10, fontWeight: 700, color: "#94a3b8", textTransform: "uppercase", marginBottom: 5 }}>
    {children}
  </div>
);
