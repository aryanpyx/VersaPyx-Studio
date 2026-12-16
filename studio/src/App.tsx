import React, { useEffect, useMemo, useRef, useState } from "react";
import { Player, PlayerRef } from "@remotion/player";
import {
  Activity,
  Bot,
  Clapperboard,
  Download,
  Film,
  FolderOpen,
  History,
  Layers,
  Moon,
  Palette,
  RefreshCw,
  RotateCcw,
  Scissors,
  Sliders,
  Sparkles,
  Square,
  Sun,
  Upload,
  Volume2,
  Wand2,
} from "lucide-react";
import { FilmCraftMaster } from "@compositions/FilmCraftMaster";
import { TimelineProps } from "@compositions/types";
import {
  ColorPreset,
  EditingPreset,
  HardwareInfo,
  MediaAsset,
  addTimelineClip,
  cancelJob,
  copilotTimelineEdit,
  deleteTimelineClip,
  fetchHealth,
  fetchJob,
  fetchMedia,
  fetchPresets,
  fetchProjectTimeline,
  fetchProjects,
  fetchSettings,
  fetchSixPassReview,
  fetchStudioActive,
  importFramecapSrt,
  importVideoToTimeline,
  openInDesktop,
  previewPlan,
  redoTimeline,
  renderEditedTimeline,
  retryJob,
  saveSetting,
  searchOpenverse,
  searchSemanticMedia,
  splitTimelineClip,
  startRenderJob,
  synthesizeVoice,
  trimTimelineClip,
  undoTimeline,
  updateTimelineClip,
  updateTimelineGlobal,
  uploadFiles,
} from "./api";
import { AntigravityModal } from "./components/AntigravityModal";
import { AudioDeliverPanel } from "./components/AudioDeliverPanel";
import { BeforeAfterPreview } from "./components/BeforeAfterPreview";
import { ClipperHubPanel } from "./components/ClipperHubPanel";
import { ColorScopesPanel } from "./components/ColorScopesPanel";
import { CreateHubPanel } from "./components/CreateHubPanel";
import { StudioOpsPanel } from "./components/StudioOpsPanel";
import { TimelineDock } from "./components/TimelineDock";
import { TweakpanePanel, VisualAdjustments } from "./components/TweakpanePanel";

type WorkspaceMode = "create" | "clipper" | "edit" | "color" | "audio" | "ops";

export default function App() {
  const [workspace, setWorkspace] = useState<WorkspaceMode>("edit");
  const [hardware, setHardware] = useState<HardwareInfo | null>(null);
  const [presets, setPresets] = useState<EditingPreset[]>([]);
  const [styleProfiles30, setStyleProfiles30] = useState<any[]>([]);
  const [colorPresets, setColorPresets] = useState<ColorPreset[]>([]);
  const [assets, setAssets] = useState<MediaAsset[]>([]);
  const [leftTab, setLeftTab] = useState<"media" | "projects">("media");
  const [mediaFilter, setMediaFilter] = useState<"all" | "video" | "image" | "audio">("all");
  const [mediaQuery, setMediaQuery] = useState("");
  const [isPlaying, setIsPlaying] = useState(false);
  const [projects, setProjects] = useState<any[]>([]);

  // Generation brief settings
  const [prompt, setPrompt] = useState(
    "Create a cinematic 30-second product launch film using raw videos and images. Start with a sharp visual hook, showcase key moments on beat, add kinetic motion typography, and finish with an animated VersaPyx Studio outro."
  );
  const [selectedPreset, setSelectedPreset] = useState("hackathon-aftermovie");
  const [aspectRatio, setAspectRatio] = useState<"16:9" | "9:16" | "1:1">("16:9");
  const [resolution, setResolution] = useState("1080p");
  const [fps, setFps] = useState<24 | 30 | 60>(30);
  const [durationSec, setDurationSec] = useState(30);
  const [colorPreset, setColorPreset] = useState("high-contrast-event-recap");
  const [language, setLanguage] = useState("en");
  const [exportFormat, setExportFormat] = useState("mp4-h264");
  const [useBlender, setUseBlender] = useState(false);
  const [scriptText, setScriptText] = useState("");
  const [voiceoverPath, setVoiceoverPath] = useState<string | null>(null);
  const [musicPath, setMusicPath] = useState<string | null>(null);

  const [openverseQuery, setOpenverseQuery] = useState("energetic electronic synth");
  const [openverseTracks, setOpenverseTracks] = useState<any[]>([]);
  const [previewMode, setPreviewMode] = useState<"player" | "compare">("player");
  const [rightTab, setRightTab] = useState<"clip" | "captions" | "tweakpane">("clip");
  const [dragOver, setDragOver] = useState(false);
  const [theme, setTheme] = useState<"dark" | "light">("dark");
  const [planSummary, setPlanSummary] = useState<any>(null);

  const [visualAdj, setVisualAdj] = useState<VisualAdjustments>({
    bloom: 0.25,
    grain: 0.04,
    vignette: 0.2,
    enable3DVfx: true,
    captionScale: 1.0,
    exposureBoost: 0.0,
  });

  // Live Active Timeline & NLE Selection
  const [plan, setPlan] = useState<any>(null);
  const [activeTimeline, setActiveTimeline] = useState<TimelineProps | null>(null);
  const [selectedClipId, setSelectedClipId] = useState<string | null>(null);
  const [currentSec, setCurrentSec] = useState(0);
  const [sixPassReview, setSixPassReview] = useState<any | null>(null);

  // Jobs & Antigravity Live Sync
  const [activeJobId, setActiveJobId] = useState<string | null>(null);
  const [jobState, setJobState] = useState<any>(null);
  const [statusBanner, setStatusBanner] = useState<string>("");
  const [copilotInput, setCopilotInput] = useState("");
  const [antigravityOpen, setAntigravityOpen] = useState(false);
  const [antigravityTab, setAntigravityTab] = useState<"connect" | "copilot" | "skills">("connect");
  const [wsConnected, setWsConnected] = useState(false);
  const [mcpMeta, setMcpMeta] = useState<{ mcp_config: any; mcp_command: string; mcp_tools?: string[]; total_skills?: number; recent_events: any[] }>({
    mcp_config: {},
    mcp_command: "",
    mcp_tools: [],
    total_skills: 212,
    recent_events: [],
  });

  const playerRef = useRef<PlayerRef | null>(null);
  const fileInputRef = useRef<HTMLInputElement | null>(null);
  const importVideoInputRef = useRef<HTMLInputElement | null>(null);
  const srtInputRef = useRef<HTMLInputElement | null>(null);
  const trimTimerRef = useRef<ReturnType<typeof setTimeout> | null>(null);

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
      fetchProjects()
        .then((pr) => setProjects(pr.projects || []))
        .catch(console.error),
      fetchStudioActive()
        .then((st) => {
          setMcpMeta({
            mcp_config: st.mcp_config || {},
            mcp_command: st.mcp_command || "",
            mcp_tools: st.mcp_tools || [],
            total_skills: st.total_skills || 212,
            recent_events: st.recent_events || [],
          });
          if (st.timeline) {
            setActiveTimeline(st.timeline);
            setAspectRatio((st.timeline.aspect_ratio as any) || "16:9");
            setFps((st.timeline.fps as any) || 30);
            setDurationSec(st.timeline.duration_sec || 30);
            setColorPreset(st.timeline.color_preset || "high-contrast-event-recap");
            if (st.timeline.clips?.[0]?.clip_id) {
              setSelectedClipId((prev) => prev || st.timeline.clips[0].clip_id);
            }
          }
          if (st.project) {
            setJobState((prev: any) => prev || { job_id: st.project.project_id, status: "completed", progress: 100, message: "Active Project Ready", result: st.project });
          }
        })
        .catch(console.error),
      fetchMedia().then((m) => setAssets(m.assets)).catch(console.error),
    ]);
  };

  useEffect(() => {
    refreshAll().catch(console.error);
  }, []);

  // Real-Time WebSocket Sync for Antigravity MCP & Backend Jobs (auto-reconnects if backend starts/restarts)
  useEffect(() => {
    const proto = window.location.protocol === "https:" ? "wss" : "ws";
    const wsUrl = `${proto}://${window.location.host}/ws/studio`;
    let ws: WebSocket | null = null;
    let disposed = false;
    let reconnectTimer: ReturnType<typeof setTimeout> | null = null;
    let hadDisconnect = false;

    const connect = () => {
      if (disposed) return;
      try {
        ws = new WebSocket(wsUrl);
        ws.onopen = () => {
          setWsConnected(true);
          if (hadDisconnect) {
            hadDisconnect = false;
            refreshAll().catch(() => {});
          }
        };
        ws.onclose = () => {
          setWsConnected(false);
          hadDisconnect = true;
          if (!disposed) {
            reconnectTimer = setTimeout(connect, 2500);
          }
        };
        ws.onerror = () => {
          setWsConnected(false);
        };
        ws.onmessage = (evt) => {
          try {
            const msg = JSON.parse(evt.data);
            setMcpMeta((prev) => ({
              ...prev,
              recent_events: [...(prev.recent_events || []).slice(-14), msg],
            }));
            if (msg.summary) {
              setStatusBanner(`[${msg.source || "Antigravity"}] ${msg.summary}`);
            }
            if (msg.timeline) {
              setActiveTimeline(msg.timeline);
              setAspectRatio((msg.timeline.aspect_ratio as any) || "16:9");
              setDurationSec(msg.timeline.duration_sec || 30);
            } else if (msg.project_id && msg.type === "project_generated") {
              fetchProjectTimeline(msg.project_id)
                .then((tl) => {
                  setActiveTimeline(tl);
                  setWorkspace("edit");
                })
                .catch(() => {});
            }
            if (msg.result) {
              setJobState({ job_id: msg.project_id || "mcp", status: "completed", progress: 100, message: msg.summary || "Updated", result: msg.result });
              fetchProjects().then((pr) => setProjects(pr.projects || [])).catch(() => {});
            }
          } catch {}
        };
      } catch {
        if (!disposed) {
          reconnectTimer = setTimeout(connect, 2500);
        }
      }
    };

    connect();
    return () => {
      disposed = true;
      if (reconnectTimer) clearTimeout(reconnectTimer);
      try {
        ws?.close();
      } catch {}
    };
  }, []);

  // Apply dark/light theme & load saved theme preference from SQLite
  useEffect(() => {
    fetchSettings()
      .then((r) => {
        const saved = r?.preferences?.["ui.theme"];
        if (saved === "light" || saved === "dark") setTheme(saved);
      })
      .catch(() => {});
  }, []);

  useEffect(() => {
    document.documentElement.setAttribute("data-theme", theme);
  }, [theme]);

  // Sync Tweakpane visual adjustments when active project changes
  useEffect(() => {
    const saved = (activeTimeline as any)?.visual_adjustments;
    if (saved && typeof saved === "object") {
      setVisualAdj((prev) => ({ ...prev, ...saved }));
    }
  }, [activeTimeline?.project_id]);

  // Build live draft storyboard preview when no saved timeline is active
  useEffect(() => {
    if (activeTimeline) return;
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
          setPlanSummary({
            asset_count: res.asset_count,
            selected_skills: res.selected_skills,
            budget: res.budget,
          });
        })
        .catch(() => {});
    }, 350);
    return () => clearTimeout(timer);
  }, [activeTimeline, prompt, selectedPreset, aspectRatio, resolution, fps, durationSec, colorPreset, assets.length]);

  // Stream active render / clip job via WebSocket first, falling back to polling
  useEffect(() => {
    if (!activeJobId) return;
    let disposed = false;
    let pollIv: ReturnType<typeof setInterval> | null = null;
    let ws: WebSocket | null = null;

    const handleJobPayload = async (j: any) => {
      if (disposed || !j) return;
      setJobState(j);
      if (["completed", "failed", "cancelled"].includes(j.status)) {
        if (pollIv) {
          clearInterval(pollIv);
          pollIv = null;
        }
        try {
          ws?.close();
        } catch {}
        if (j.status === "failed") {
          setStatusBanner(`Job failed: ${j.error || j.message || "Unknown error"}`);
        } else if (j.status === "cancelled") {
          setStatusBanner("Job cancelled.");
        } else if (j.status === "completed") {
          fetchProjects().then((pr) => setProjects(pr.projects || [])).catch(() => {});
          if (j.result?.project_id) {
            const tl = await fetchProjectTimeline(j.result.project_id);
            setActiveTimeline(tl);
            setSelectedClipId(tl.clips?.[0]?.clip_id || null);
            setWorkspace("edit");
            if (j.result?.six_pass_review) setSixPassReview(j.result.six_pass_review);
          }
        }
      }
    };

    const startPolling = () => {
      if (pollIv || disposed) return;
      pollIv = setInterval(async () => {
        try {
          const j = await fetchJob(activeJobId);
          await handleJobPayload(j);
        } catch {
          if (pollIv) clearInterval(pollIv);
        }
      }, 900);
    };

    try {
      const proto = window.location.protocol === "https:" ? "wss:" : "ws:";
      ws = new WebSocket(`${proto}//${window.location.host}/ws/jobs/${encodeURIComponent(activeJobId)}`);
      ws.onmessage = (evt) => {
        try {
          handleJobPayload(JSON.parse(evt.data));
        } catch {}
      };
      ws.onerror = () => startPolling();
      ws.onclose = () => {
        if (!disposed) startPolling();
      };
    } catch {
      startPolling();
    }

    return () => {
      disposed = true;
      if (pollIv) clearInterval(pollIv);
      try {
        ws?.close();
      } catch {}
    };
  }, [activeJobId]);

  const currentPresetObj = useMemo(
    () => presets.find((p) => p.id === selectedPreset) || presets[0],
    [presets, selectedPreset]
  );

  const previewProps: TimelineProps = useMemo(() => {
    if (activeTimeline) {
      return {
        ...activeTimeline,
        assetBaseUrl: activeTimeline.assetBaseUrl || "/api/media",
        enable3DVfx: visualAdj.enable3DVfx,
        vfx_global: {
          ...(activeTimeline.vfx_global || {}),
          bloom: visualAdj.bloom,
          grain: visualAdj.grain,
          vignette: visualAdj.vignette,
          exposureBoost: visualAdj.exposureBoost,
          captionScale: visualAdj.captionScale,
        },
      };
    }
    const w = aspectRatio === "9:16" ? 1080 : aspectRatio === "1:1" ? 1080 : 1920;
    const h = aspectRatio === "9:16" ? 1920 : aspectRatio === "1:1" ? 1080 : 1080;
    const assetLookup = new Map(assets.map((a) => [a.asset_id, a]));
    const scenes = plan?.scenes || [];
    return {
      project_id: plan?.project_id || "draft_preview",
      width: w,
      height: h,
      fps,
      duration_sec: plan?.target_duration_sec || durationSec,
      aspect_ratio: aspectRatio,
      preset_id: selectedPreset,
      color_preset: colorPreset,
      assetBaseUrl: "/api/media",
      palette: plan?.palette || currentPresetObj?.palette || {
        primary: "#8b5cf6",
        secondary: "#38bdf8",
        accent: "#fbbf24",
        background: "#070910",
        textPrimary: "#f8fafc",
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
        exposureBoost: visualAdj.exposureBoost,
        captionScale: visualAdj.captionScale,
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
          color_grade: { preset: colorPreset },
          motion_overlay: {
            role: s.role,
            title: s.title_text,
            subtitle: s.subtitle_text,
            lowerThirdTitle: s.lower_third_title,
            lowerThirdSubtitle: s.lower_third_subtitle,
            scale: 1,
            rotation: 0,
            opacity: 1,
          },
          vfx: {},
          sfx_cue: s.sfx_cue || "none",
        };
      }),
    };
  }, [activeTimeline, plan, assets, aspectRatio, fps, durationSec, selectedPreset, colorPreset, currentPresetObj, visualAdj]);

  const activeProjectId = activeTimeline?.project_id || null;
  const selectedClip = useMemo(
    () => previewProps.clips.find((c) => c.clip_id === selectedClipId) || previewProps.clips[0] || null,
    [previewProps.clips, selectedClipId]
  );
  const filteredAssets = useMemo(
    () => (mediaFilter === "all" ? assets : assets.filter((a) => a.kind === mediaFilter)),
    [assets, mediaFilter]
  );

  // Sync Timeline playhead & playback button live with Remotion Player
  useEffect(() => {
    const player = playerRef.current;
    if (!player) return;
    const safeFps = Math.max(1, previewProps.fps || 30);
    const onFrame = (e: { detail: { frame: number } }) => {
      setCurrentSec(Number((e.detail.frame / safeFps).toFixed(2)));
    };
    const onPlay = () => setIsPlaying(true);
    const onPause = () => setIsPlaying(false);
    player.addEventListener("frameupdate", onFrame);
    player.addEventListener("seeked", onFrame);
    player.addEventListener("play", onPlay);
    player.addEventListener("pause", onPause);
    player.addEventListener("ended", onPause);
    return () => {
      player.removeEventListener("frameupdate", onFrame);
      player.removeEventListener("seeked", onFrame);
      player.removeEventListener("play", onPlay);
      player.removeEventListener("pause", onPause);
      player.removeEventListener("ended", onPause);
    };
  }, [activeProjectId, previewProps.fps, workspace, previewMode]);

  // NLE Keyboard Shortcuts (Space play/pause, arrows scrub, Ctrl+Z/Y undo/redo)
  useEffect(() => {
    const onKeyDown = (e: KeyboardEvent) => {
      const target = e.target as HTMLElement | null;
      if (target && (["INPUT", "TEXTAREA", "SELECT"].includes(target.tagName) || target.isContentEditable)) {
        return;
      }
      if (e.code === "Space" && (workspace === "edit" || workspace === "color")) {
        e.preventDefault();
        playerRef.current?.toggle();
      } else if (e.key === "ArrowLeft" && (workspace === "edit" || workspace === "color")) {
        e.preventDefault();
        const step = e.shiftKey ? 0.1 : 0.5;
        const nextSec = Math.max(0, currentSec - step);
        setCurrentSec(nextSec);
        playerRef.current?.seekTo(Math.round(nextSec * previewProps.fps));
      } else if (e.key === "ArrowRight" && (workspace === "edit" || workspace === "color")) {
        e.preventDefault();
        const step = e.shiftKey ? 0.1 : 0.5;
        const nextSec = Math.min(previewProps.duration_sec, currentSec + step);
        setCurrentSec(nextSec);
        playerRef.current?.seekTo(Math.round(nextSec * previewProps.fps));
      } else if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "z" && activeProjectId) {
        e.preventDefault();
        const fn = e.shiftKey ? redoTimeline : undoTimeline;
        fn(activeProjectId).then((r) => r.timeline && setActiveTimeline(r.timeline)).catch(() => {});
      } else if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "y" && activeProjectId) {
        e.preventDefault();
        redoTimeline(activeProjectId).then((r) => r.timeline && setActiveTimeline(r.timeline)).catch(() => {});
      }
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [workspace, currentSec, previewProps.fps, previewProps.duration_sec, activeProjectId]);

  const handleUpload = async (files: FileList | null, category = "auto", openInNle = false) => {
    if (!files || files.length === 0) return;
    setStatusBanner("Uploading media...");
    try {
      const res = await uploadFiles(files, category);
      const m = await fetchMedia();
      setAssets(m.assets);
      if (openInNle && res.uploaded?.[0]?.path) {
        await handleImportFullVideo(res.uploaded[0].path);
      } else {
        setStatusBanner(`Uploaded ${res.uploaded?.length || 0} asset(s) to Media Bin.`);
      }
    } catch (err) {
      setStatusBanner(`Upload failed: ${String(err)}`);
    }
  };

  const handleImportFullVideo = async (videoPath: string) => {
    setStatusBanner("Importing full video & detecting scene cuts into NLE timeline...");
    try {
      const res = await importVideoToTimeline(videoPath, true, colorPreset);
      if (res.timeline) {
        setActiveTimeline(res.timeline);
        setSelectedClipId(res.timeline.clips?.[0]?.clip_id || null);
        setAspectRatio(res.timeline.aspect_ratio || "16:9");
        setFps(res.timeline.fps || 30);
        setDurationSec(res.timeline.duration_sec || 30);
        setWorkspace("edit");
        setStatusBanner(`Loaded '${res.project_id}' (${res.timeline.clips?.length || 0} editable scene clips).`);
        fetchProjects().then((pr) => setProjects(pr.projects || [])).catch(() => {});
      }
    } catch (err) {
      setStatusBanner(`Video import failed: ${String(err)}`);
    }
  };

  const handleGenerateFullVideo = async () => {
    try {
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
        use_blender: useBlender,
      });
      setActiveJobId(job_id);
      setJobState({ job_id, status: "queued", progress: 2, message: "Starting VersaPyx Studio Autonomous Generation..." });
    } catch (err) {
      setStatusBanner(`Render start failed: ${String(err)}`);
    }
  };

  const handleExportEditedTimeline = async () => {
    if (!activeProjectId) return handleGenerateFullVideo();
    try {
      const { job_id } = await renderEditedTimeline(activeProjectId, {
        export_format: exportFormat,
        resolution,
        fps,
        use_remotion: true,
        generate_fcproj: true,
      });
      setActiveJobId(job_id);
      setJobState({ job_id, status: "queued", progress: 4, message: `Exporting edited timeline (${activeProjectId})...` });
    } catch (err) {
      setStatusBanner(`Export failed: ${String(err)}`);
    }
  };

  const handleRunCopilot = async (instruction: string) => {
    if (!instruction.trim()) return;
    if (!activeProjectId) {
      setStatusBanner("Load, import, or generate a project first to run live timeline edits.");
      return;
    }
    try {
      const res = await copilotTimelineEdit(activeProjectId, instruction, currentSec, selectedClipId);
      if (res.timeline) setActiveTimeline(res.timeline);
      setStatusBanner(res.summary || "Applied AI timeline command.");
      setCopilotInput("");
    } catch (err) {
      setStatusBanner(`Copilot error: ${String(err)}`);
    }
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
      setSelectedClipId(tl.clips?.[0]?.clip_id || null);
      setWorkspace("edit");
    } catch {}
    setJobState({ job_id: proj.project_id, status: "completed", progress: 100, message: "Loaded project in NLE", result: proj });
  };

  const mutateClip = async (clipId: string, patch: Record<string, unknown>) => {
    if (!activeProjectId) return;
    const res = await updateTimelineClip(activeProjectId, clipId, patch);
    if (res.timeline) setActiveTimeline(res.timeline);
  };

  const handleSplit = async (clipId: string, atSec: number) => {
    if (!activeProjectId) return;
    const res = await splitTimelineClip(activeProjectId, clipId, atSec);
    if (res.timeline) {
      setActiveTimeline(res.timeline);
      setStatusBanner(`Split ${clipId} at ${atSec.toFixed(2)}s`);
    }
  };

  const handleTrimOptimistic = (clipId: string, startSec: number, durSec: number) => {
    if (!activeTimeline) return;
    setActiveTimeline({
      ...activeTimeline,
      clips: activeTimeline.clips.map((c) => (c.clip_id === clipId ? { ...c, start_sec: startSec, duration_sec: durSec } : c)),
    });
    if (trimTimerRef.current) clearTimeout(trimTimerRef.current);
    trimTimerRef.current = setTimeout(() => {
      if (activeProjectId) {
        trimTimelineClip(activeProjectId, { clip_id: clipId, start_sec: startSec, duration_sec: durSec }).then((r) => {
          if (r.timeline) setActiveTimeline(r.timeline);
        });
      }
    }, 180);
  };

  const firstVisual = useMemo(() => {
    const tlClips = activeTimeline?.clips || [];
    const activeClip = tlClips.find((c: any) => c.preview_url && (c.asset_kind === "image" || c.asset_kind === "video"));
    if (activeClip?.preview_url) {
      return { preview_url: activeClip.preview_url, kind: activeClip.asset_kind };
    }
    return assets.find((a) => a.kind === "image" || a.kind === "video");
  }, [activeTimeline, assets]);
  const showTimelineWorkspace = workspace === "edit" || workspace === "color";

  return (
    <div
      className="studio-shell"
      style={{ gridTemplateRows: showTimelineWorkspace ? "56px minmax(0, 1fr) 236px" : "56px minmax(0, 1fr) 0px" }}
    >
      {/* Top Product Studio Navigation Bar */}
      <header className="topbar">
        <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
          <div
            style={{
              width: 32,
              height: 32,
              borderRadius: 9,
              background: "#19191b",
              border: "1px solid rgba(56,189,248,0.35)",
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              overflow: "hidden",
            }}
          >
            <img src="/versapyx.png" alt="VersaPyx Studio" style={{ width: 28, height: 28, objectFit: "contain" }} />
          </div>
          <div>
            <div style={{ fontWeight: 900, fontSize: 13.5, letterSpacing: "-0.02em", display: "flex", alignItems: "center", gap: 7 }}>
              <span>
                VERSAPYX <span style={{ color: "#38bdf8", fontWeight: 600 }}>STUDIO</span>
              </span>
              {activeProjectId && (
                <span style={{ fontSize: 10, padding: "2px 7px", borderRadius: 99, background: "rgba(56,189,248,0.12)", color: "#7dd3fc", border: "1px solid rgba(56,189,248,0.3)" }}>
                  {activeProjectId}
                </span>
              )}
            </div>
            <div style={{ fontSize: 10, color: "#94a3b8", whiteSpace: "nowrap", overflow: "hidden", textOverflow: "ellipsis", maxWidth: 270 }}>
              {hardware ? `${hardware.gpu_name || "CPU"} · ${hardware.preferred_video_encoder} · ${hardware.ram_total_gb}GB RAM` : "Connecting engine..."}
            </div>
          </div>
        </div>

        {/* 6 Workspaces (DaVinci / FilmCraft + Studio Ops Architecture) */}
        <nav className="nav-pills" aria-label="Primary Workspaces">
          {[
            ["create", "AI Create", Wand2],
            ["clipper", "Shorts & Clip", Scissors],
            ["edit", "Edit NLE", Film],
            ["color", "Color & Scopes", Palette],
            ["audio", "Audio & Deliver", Volume2],
            ["ops", "Studio Ops", Activity],
          ].map(([id, label, Icon]: any) => (
            <button
              key={id}
              type="button"
              aria-pressed={workspace === id}
              className={`nav-pill ${workspace === id ? "active" : ""}`}
              onClick={() => setWorkspace(id)}
            >
              <Icon size={13} /> {label}
            </button>
          ))}
        </nav>

        {/* Right Global Action Strip */}
        <div style={{ display: "flex", alignItems: "center", gap: 7 }}>
          <button
            className="btn btn-icon"
            title={`Switch to ${theme === "dark" ? "Light" : "Dark"} Theme`}
            aria-label={`Switch to ${theme === "dark" ? "Light" : "Dark"} Theme`}
            onClick={() => {
              const next = theme === "dark" ? "light" : "dark";
              setTheme(next);
              saveSetting("ui.theme", next, false).catch(() => {});
            }}
          >
            {theme === "dark" ? <Sun size={13} color="#fbbf24" /> : <Moon size={13} color="#0284c7" />}
          </button>
          <button
            className="btn"
            onClick={() => {
              setAntigravityTab("connect");
              setAntigravityOpen(true);
            }}
            style={{ borderColor: wsConnected ? "rgba(76,195,138,0.45)" : "rgba(56,189,248,0.35)" }}
          >
            <span style={{ width: 7, height: 7, borderRadius: "50%", background: wsConnected ? "#4cc38a" : "#fbbf24" }} />
            <Bot size={13} color="#38bdf8" /> Antigravity MCP
          </button>

          <button
            className="btn"
            onClick={() => {
              setAntigravityTab("skills");
              setAntigravityOpen(true);
            }}
            title="Browse 212 AI Skills and Desktop Software Engine Capabilities"
          >
            <Sparkles size={13} color="#4cc38a" /> Skills ({mcpMeta.total_skills || 212})
          </button>

          <button className="btn" onClick={() => importVideoInputRef.current?.click()} title="Upload & open any full video directly inside the NLE Editor">
            <FolderOpen size={13} color="#38bdf8" /> Import Video
          </button>
          <input ref={importVideoInputRef} type="file" accept="video/*" hidden onChange={(e) => handleUpload(e.target.files, "videos", true)} />

          {jobState?.result?.output_path && (
            <a
              className="btn"
              href={`/api/download?path=${encodeURIComponent(jobState.result.output_path)}`}
              style={{ textDecoration: "none", borderColor: "rgba(16,185,129,0.45)", color: "#6ee7b7" }}
            >
              <Download size={13} /> Download
            </a>
          )}

          {jobState && ["queued", "running"].includes(jobState.status) ? (
            <button className="btn btn-danger" onClick={() => cancelJob(jobState.job_id)}>
              <Square size={12} /> Cancel ({jobState.progress}%)
            </button>
          ) : jobState?.status === "failed" ? (
            <button
              className="btn btn-accent"
              onClick={async () => {
                const { job_id } = await retryJob(jobState.job_id);
                setActiveJobId(job_id);
              }}
            >
              <RotateCcw size={13} /> Retry
            </button>
          ) : (
            <button className="btn btn-primary" onClick={workspace === "create" ? handleGenerateFullVideo : handleExportEditedTimeline}>
              <Sparkles size={13} /> {workspace === "create" || !activeProjectId ? "Generate Video" : "Export Edited"}
            </button>
          )}
        </div>
      </header>

      {/* Main Content Area Switched by Workspace */}
      {workspace === "create" ? (
        <CreateHubPanel
          prompt={prompt}
          scriptText={scriptText}
          selectedPreset={selectedPreset}
          aspectRatio={aspectRatio}
          resolution={resolution}
          fps={fps}
          durationSec={durationSec}
          language={language}
          useBlender={useBlender}
          presets={presets}
          styleProfiles30={styleProfiles30}
          musicPath={musicPath}
          voiceoverPath={voiceoverPath}
          openverseQuery={openverseQuery}
          openverseTracks={openverseTracks}
          onChangePrompt={setPrompt}
          onChangeScript={setScriptText}
          onSelectPreset={(pid) => {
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
          onChangeAspect={setAspectRatio}
          onChangeResolution={setResolution}
          onChangeFps={setFps}
          onChangeDuration={setDurationSec}
          onChangeLanguage={setLanguage}
          onChangeUseBlender={setUseBlender}
          onChangeOpenverseQuery={setOpenverseQuery}
          onSearchOpenverse={async () => {
            const r = await searchOpenverse(openverseQuery);
            setOpenverseTracks(r.results || []);
          }}
          onSelectMusic={setMusicPath}
          onSynthVoice={async () => {
            const vp = language === "hi" ? "hindi-narrator" : language === "hinglish" ? "hinglish-narrator" : "documentary-narrator";
            const res = await synthesizeVoice(scriptText, vp, language);
            if (res.master_wav) {
              setVoiceoverPath(res.master_wav);
              setStatusBanner(`Synthesized local AI voiceover (${res.total_duration_sec}s)`);
            }
          }}
          onGenerate={handleGenerateFullVideo}
          planSummary={planSummary}
        />
      ) : workspace === "ops" ? (
        <StudioOpsPanel
          activeProjectId={activeProjectId}
          theme={theme}
          onChangeTheme={(next) => {
            setTheme(next);
            saveSetting("ui.theme", next, false).catch(() => {});
          }}
          onStatusMsg={setStatusBanner}
          onMonitorJob={(jid, label) => {
            setActiveJobId(jid);
            setJobState({ job_id: jid, status: "running", progress: 15, message: label });
          }}
        />
      ) : workspace === "clipper" ? (
        <ClipperHubPanel
          mediaAssets={assets}
          onStartJob={(jid, label) => {
            setActiveJobId(jid);
            setJobState({ job_id: jid, status: "running", progress: 15, message: label });
          }}
          onImportVideoToNle={handleImportFullVideo}
          onStatusMsg={setStatusBanner}
        />
      ) : workspace === "audio" ? (
        <AudioDeliverPanel
          projectId={activeProjectId}
          audioMix={(activeTimeline?.audio_mix as any) || {}}
          resolution={resolution}
          fps={fps}
          exportFormat={exportFormat}
          sixPassReview={sixPassReview || jobState?.result?.six_pass_review || null}
          outputPath={jobState?.result?.output_path || null}
          onChangeResolution={setResolution}
          onChangeFps={setFps}
          onChangeExportFormat={setExportFormat}
          onUpdateAudioMix={async (patch) => {
            if (!activeProjectId) return;
            const res = await updateTimelineGlobal(activeProjectId, { audio_mix: patch });
            if (res.timeline) setActiveTimeline(res.timeline);
          }}
          onExportEdited={handleExportEditedTimeline}
          onRunReview={async () => {
            if (!activeProjectId) return;
            const rev = await fetchSixPassReview(activeProjectId);
            setSixPassReview(rev);
          }}
          onOpenDesktop={async () => {
            if (!activeProjectId) return;
            const r = await openInDesktop(activeProjectId);
            setStatusBanner(r.launched ? "Launched .fcproj in FilmCraft.exe" : r.error || "Desktop ready");
          }}
        />
      ) : (
        /* Shared Multi-Track NLE Monitor Shell for Edit NLE + Color & Scopes */
        <div className="workspace-grid">
          {/* Left Bin: Media & Saved Projects */}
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
            <div style={{ display: "flex", borderBottom: "1px solid rgba(148,163,184,0.12)" }}>
              {[
                ["media", `Media Bin (${assets.length})`],
                ["projects", `Projects (${projects.length})`],
              ].map(([id, label]) => (
                <button
                  key={id}
                  onClick={() => setLeftTab(id as any)}
                  style={{
                    flex: 1,
                    padding: "9px 6px",
                    border: "none",
                    background: leftTab === id ? "#131826" : "transparent",
                    color: leftTab === id ? "#38bdf8" : "#94a3b8",
                    fontWeight: 700,
                    fontSize: 11,
                    cursor: "pointer",
                    borderBottom: leftTab === id ? "2px solid #38bdf8" : "2px solid transparent",
                  }}
                >
                  {label}
                </button>
              ))}
            </div>

            <div className="panel-scroll">
              {leftTab === "media" ? (
                <>
                  <div style={{ display: "flex", gap: 6, marginBottom: 8 }}>
                    <button className="btn" style={{ flex: 1 }} onClick={() => fileInputRef.current?.click()}>
                      <Upload size={12} /> Upload Media
                    </button>
                    <button className="btn btn-icon" onClick={refreshAll}>
                      <RefreshCw size={12} />
                    </button>
                    <input ref={fileInputRef} type="file" multiple hidden onChange={(e) => handleUpload(e.target.files)} />
                  </div>

                  <div
                    style={{
                      border: `1.5px dashed ${dragOver ? "#38bdf8" : "rgba(148,163,184,0.22)"}`,
                      borderRadius: 9,
                      padding: 9,
                      textAlign: "center",
                      fontSize: 10.5,
                      color: "#94a3b8",
                      marginBottom: 8,
                    }}
                  >
                    Drag clips/images/audio here · Or import full MP4 to cut
                  </div>

                  <div style={{ display: "flex", gap: 6, marginBottom: 10 }}>
                    <input className="input" placeholder="Semantic clip search..." value={mediaQuery} onChange={(e) => setMediaQuery(e.target.value)} />
                    <button
                      className="btn btn-icon"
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

                  <div style={{ display: "flex", gap: 4, marginBottom: 8 }}>
                    {(["all", "video", "image", "audio"] as const).map((k) => (
                      <button
                        key={k}
                        className={`btn btn-icon ${mediaFilter === k ? "btn-primary" : ""}`}
                        style={{ flex: 1, fontSize: 10 }}
                        onClick={() => setMediaFilter(k)}
                      >
                        {k === "all" ? "All" : k === "video" ? "Video" : k === "image" ? "Img" : "Audio"}
                      </button>
                    ))}
                  </div>

                  {filteredAssets.map((a) => (
                    <div key={a.asset_id} className="card" style={{ padding: 8 }}>
                      <div style={{ display: "flex", gap: 8, alignItems: "center" }}>
                        <div style={{ width: 46, height: 34, borderRadius: 6, overflow: "hidden", background: "#070910", flexShrink: 0, display: "flex", alignItems: "center", justifyContent: "center" }}>
                          {a.preview_url && a.kind === "image" ? (
                            <img src={a.preview_url} alt={a.filename} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
                          ) : (
                            <Film size={15} color="#38bdf8" />
                          )}
                        </div>
                        <div style={{ minWidth: 0, flex: 1 }}>
                          <div style={{ fontSize: 11, fontWeight: 700, whiteSpace: "nowrap", overflow: "hidden", textOverflow: "ellipsis" }}>{a.filename}</div>
                          <div style={{ fontSize: 9.5, color: "#94a3b8" }}>
                            {a.kind} · {a.width}x{a.height}
                          </div>
                        </div>
                      </div>
                      <div style={{ display: "flex", gap: 5, marginTop: 6 }}>
                        {a.kind === "video" && (
                          <button className="btn btn-icon" style={{ flex: 1 }} onClick={() => handleImportFullVideo(a.path)}>
                            Edit Full Video
                          </button>
                        )}
                        {activeProjectId && (a.kind === "video" || a.kind === "image") && (
                          <button
                            className="btn btn-icon"
                            style={{ flex: 1 }}
                            onClick={async () => {
                              const r = await addTimelineClip(activeProjectId, {
                                asset_path: a.path,
                                asset_kind: a.kind,
                                track: "V1",
                                duration_sec: a.kind === "video" ? Math.min(8, a.duration_sec || 4) : 4,
                              });
                              if (r.timeline) setActiveTimeline(r.timeline);
                            }}
                          >
                            + Add Track
                          </button>
                        )}
                      </div>
                    </div>
                  ))}
                </>
              ) : projects.length === 0 ? (
                <div style={{ fontSize: 12, color: "#94a3b8" }}>No saved projects yet. Generate or import a video.</div>
              ) : (
                <>
                  {activeProjectId && (
                    <button
                      className="btn"
                      style={{ width: "100%", marginBottom: 8 }}
                      onClick={() => {
                        setActiveTimeline(null);
                        setSelectedClipId(null);
                        setWorkspace("create");
                        setStatusBanner("Started clean draft sequence.");
                      }}
                    >
                      + Start New Draft Video
                    </button>
                  )}
                  {projects.map((p) => (
                  <div key={p.project_id} className="card">
                    <div style={{ display: "flex", justifyContent: "space-between", fontSize: 11, fontWeight: 700 }}>
                      <span>{p.preset_id}</span>
                      <span style={{ color: "#38bdf8" }}>{p.aspect_ratio} · {Math.round(p.duration_sec || 0)}s</span>
                    </div>
                    <div style={{ fontSize: 10, color: "#94a3b8", margin: "4px 0 8px" }}>{(p.prompt || p.project_id).slice(0, 75)}</div>
                    <button className="btn btn-primary" style={{ width: "100%" }} onClick={() => handleLoadProject(p)}>
                      <History size={12} /> Open in NLE Editor
                    </button>
                  </div>
                ))}
                </>
              )}
            </div>
          </aside>

          {/* Center: Program Monitor + Status + Live Antigravity Copilot Bar */}
          <main style={{ display: "flex", flexDirection: "column", minHeight: 0, padding: 10, gap: 8 }}>
            <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", gap: 8 }}>
              <div style={{ fontSize: 11, color: statusBanner ? "#34d399" : "#94a3b8", fontWeight: 600, whiteSpace: "nowrap", overflow: "hidden", textOverflow: "ellipsis" }}>
                {statusBanner || "PROGRAM MONITOR · Live Remotion 4 + Three.Quarks Composite"}
              </div>
              <div style={{ display: "flex", gap: 6 }}>
                <button className="btn btn-icon" onClick={() => setPreviewMode(previewMode === "player" ? "compare" : "player")}>
                  <Layers size={12} /> {previewMode === "player" ? "Before / After Wipe" : "Monitor View"}
                </button>
              </div>
            </div>

            {jobState && ["queued", "running"].includes(jobState.status) && (
              <div className="card" style={{ marginBottom: 0, padding: "7px 12px" }}>
                <div style={{ fontSize: 11, fontWeight: 700, marginBottom: 4 }}>
                  [{jobState.status.toUpperCase()}] {jobState.message} ({jobState.progress || 0}%)
                </div>
                <div style={{ height: 5, background: "#080b13", borderRadius: 99, overflow: "hidden" }}>
                  <div style={{ width: `${jobState.progress || 0}%`, height: "100%", background: "linear-gradient(90deg, #8b5cf6, #38bdf8)" }} />
                </div>
              </div>
            )}

            {/* Program Monitor */}
            <div
              style={{
                flex: 1,
                minHeight: 0,
                background: "#04060b",
                borderRadius: 12,
                border: "1px solid rgba(148,163,184,0.16)",
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                padding: 8,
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

            {/* In-App Antigravity / AI Copilot Command Bar */}
            <div style={{ display: "flex", gap: 6, alignItems: "center" }}>
              <div style={{ display: "flex", alignItems: "center", gap: 6, flex: 1, background: "#0d111b", border: "1px solid rgba(139,92,246,0.35)", borderRadius: 9, padding: "4px 8px" }}>
                <Bot size={15} color="#c084fc" />
                <input
                  value={copilotInput}
                  onChange={(e) => setCopilotInput(e.target.value)}
                  onKeyDown={(e) => e.key === "Enter" && handleRunCopilot(copilotInput)}
                  placeholder="AI Timeline Copilot (or Antigravity MCP): e.g. 'split at 4s', 'teal and orange', 'speed 1.5x', 'switch to 9:16'..."
                  style={{ flex: 1, background: "transparent", border: "none", color: "#f8fafc", fontSize: 11.5, outline: "none" }}
                />
              </div>
              <button className="btn btn-primary" onClick={() => handleRunCopilot(copilotInput)}>
                <Wand2 size={13} /> Run AI Edit
              </button>
            </div>
          </main>

          {/* Right Inspector Panel (Switched cleanly for Edit NLE vs Color & Scopes) */}
          <aside className="panel panel-right">
            {workspace === "color" ? (
              <div className="panel-scroll">
                <ColorScopesPanel
                  selectedClip={selectedClip}
                  globalColorPreset={previewProps.color_preset || colorPreset}
                  colorPresets={colorPresets}
                  previewImageUrl={firstVisual?.preview_url}
                  onUpdateClipColor={(patch) => {
                    if (!selectedClip) return;
                    mutateClip(selectedClip.clip_id, { color_grade: patch });
                  }}
                  onUpdateGlobalLut={async (pid) => {
                    setColorPreset(pid);
                    if (activeProjectId) {
                      const r = await updateTimelineGlobal(activeProjectId, { color_preset: pid });
                      if (r.timeline) setActiveTimeline(r.timeline);
                    }
                  }}
                />
              </div>
            ) : (
              <>
                <div style={{ display: "flex", borderBottom: "1px solid rgba(148,163,184,0.12)" }}>
                  {[
                    ["clip", "Clip & Motion"],
                    ["captions", "Captions & Titles"],
                    ["tweakpane", "3D VFX"],
                  ].map(([id, label]) => (
                    <button
                      key={id}
                      onClick={() => setRightTab(id as any)}
                      style={{
                        flex: 1,
                        padding: "9px 6px",
                        border: "none",
                        background: rightTab === id ? "#131826" : "transparent",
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
                  {rightTab === "clip" && (
                    <>
                      <div className="card">
                        <div style={{ fontSize: 10, fontWeight: 700, color: "#94a3b8", marginBottom: 6 }}>
                          SELECTED CLIP: <span style={{ color: "#38bdf8" }}>{selectedClip?.clip_id || "None"}</span>
                        </div>
                        {selectedClip ? (
                          <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
                            <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 8 }}>
                              <div>
                                <div style={{ fontSize: 10, color: "#94a3b8", marginBottom: 3 }}>SPEED ({selectedClip.speed}x)</div>
                                <input
                                  type="range"
                                  min={0.25}
                                  max={3}
                                  step={0.05}
                                  value={selectedClip.speed || 1}
                                  onChange={(e) => activeProjectId && trimTimelineClip(activeProjectId, { clip_id: selectedClip.clip_id, speed: Number(e.target.value) }).then((r) => r.timeline && setActiveTimeline(r.timeline))}
                                  style={{ width: "100%" }}
                                />
                              </div>
                              <div>
                                <div style={{ fontSize: 10, color: "#94a3b8", marginBottom: 3 }}>OPACITY ({Math.round(((selectedClip.motion_overlay?.opacity as number) ?? 1) * 100)}%)</div>
                                <input
                                  type="range"
                                  min={0.1}
                                  max={1}
                                  step={0.05}
                                  value={(selectedClip.motion_overlay?.opacity as number) ?? 1}
                                  onChange={(e) => mutateClip(selectedClip.clip_id, { motion_overlay: { opacity: Number(e.target.value) } })}
                                  style={{ width: "100%" }}
                                />
                              </div>
                            </div>

                            <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 8 }}>
                              <div>
                                <div style={{ fontSize: 10, color: "#94a3b8", marginBottom: 3 }}>SCALE ({((selectedClip.motion_overlay?.scale as number) ?? 1).toFixed(2)}x)</div>
                                <input
                                  type="range"
                                  min={0.5}
                                  max={2}
                                  step={0.02}
                                  value={(selectedClip.motion_overlay?.scale as number) ?? 1}
                                  onChange={(e) => mutateClip(selectedClip.clip_id, { motion_overlay: { scale: Number(e.target.value) } })}
                                  style={{ width: "100%" }}
                                />
                              </div>
                              <div>
                                <div style={{ fontSize: 10, color: "#94a3b8", marginBottom: 3 }}>ROTATION ({Math.round((selectedClip.motion_overlay?.rotation as number) ?? 0)}°)</div>
                                <input
                                  type="range"
                                  min={-45}
                                  max={45}
                                  step={1}
                                  value={(selectedClip.motion_overlay?.rotation as number) ?? 0}
                                  onChange={(e) => mutateClip(selectedClip.clip_id, { motion_overlay: { rotation: Number(e.target.value) } })}
                                  style={{ width: "100%" }}
                                />
                              </div>
                            </div>

                            <div>
                              <div style={{ fontSize: 10, color: "#94a3b8", marginBottom: 3 }}>CAMERA MOTION</div>
                              <select
                                className="select"
                                value={selectedClip.camera_motion || "ken-burns-in"}
                                onChange={(e) => mutateClip(selectedClip.clip_id, { camera_motion: e.target.value })}
                              >
                                <option value="static">Static Lock</option>
                                <option value="ken-burns-in">Ken Burns Push-In</option>
                                <option value="ken-burns-out">Ken Burns Pull-Out</option>
                                <option value="pan-left">Smooth Pan Left</option>
                                <option value="pan-right">Smooth Pan Right</option>
                              </select>
                            </div>

                            <div>
                              <div style={{ fontSize: 10, color: "#94a3b8", marginBottom: 3 }}>TRANSITION IN</div>
                              <select
                                className="select"
                                value={selectedClip.transition_in || "cross-dissolve"}
                                onChange={(e) => mutateClip(selectedClip.clip_id, { transition_in: e.target.value })}
                              >
                                <option value="cross-dissolve">Cross Dissolve</option>
                                <option value="fade-in">Fade From Black</option>
                                <option value="whip-pan">Whip Pan Blur</option>
                                <option value="zoom-punch">Zoom Punch</option>
                                <option value="slide-wipe">Slide Wipe</option>
                                <option value="hard-cut">Hard Cut</option>
                              </select>
                            </div>

                            <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 8 }}>
                              <button
                                className="btn"
                                onClick={() => activeProjectId && updateTimelineGlobal(activeProjectId, { aspect_ratio: previewProps.aspect_ratio === "9:16" ? "16:9" : "9:16" }).then((r) => r.timeline && setActiveTimeline(r.timeline))}
                              >
                                Aspect: {previewProps.aspect_ratio}
                              </button>
                              <button className="btn" onClick={() => setWorkspace("color")}>
                                <Sliders size={12} /> Grade Clip
                              </button>
                            </div>
                          </div>
                        ) : (
                          <div style={{ fontSize: 11, color: "#94a3b8" }}>Click a clip on the timeline below to inspect or trim it.</div>
                        )}
                      </div>
                    </>
                  )}

                  {rightTab === "captions" && (
                    <>
                      {selectedClip && (
                        <div className="card">
                          <div style={{ fontSize: 10, fontWeight: 700, color: "#94a3b8", marginBottom: 6 }}>CLIP TITLE &amp; LOWER THIRD ({selectedClip.clip_id})</div>
                          <input
                            className="input"
                            style={{ marginBottom: 6 }}
                            placeholder="Kinetic Headline Title..."
                            value={selectedClip.motion_overlay?.title || ""}
                            onChange={(e) => mutateClip(selectedClip.clip_id, { motion_overlay: { title: e.target.value } })}
                          />
                          <input
                            className="input"
                            style={{ marginBottom: 6 }}
                            placeholder="Eyebrow Badge / Subtitle..."
                            value={selectedClip.motion_overlay?.subtitle || ""}
                            onChange={(e) => mutateClip(selectedClip.clip_id, { motion_overlay: { subtitle: e.target.value } })}
                          />
                          <input
                            className="input"
                            placeholder="Speaker / Lower Third Name..."
                            value={selectedClip.motion_overlay?.lowerThirdTitle || ""}
                            onChange={(e) => mutateClip(selectedClip.clip_id, { motion_overlay: { lowerThirdTitle: e.target.value } })}
                          />
                        </div>
                      )}

                      <div className="card">
                        <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", gap: 8, marginBottom: 8, flexWrap: "wrap" }}>
                          <div style={{ fontSize: 10, fontWeight: 700, color: "#94a3b8" }}>
                            WORD-SYNCED CAPTIONS ({previewProps.captions?.length || 0})
                          </div>
                          <div style={{ display: "flex", gap: 5, flexWrap: "wrap" }}>
                            {activeProjectId && (
                              <>
                                <a
                                  className="btn btn-icon"
                                  href={`/api/framecap/export-srt/${encodeURIComponent(activeProjectId)}`}
                                  style={{ textDecoration: "none" }}
                                >
                                  Export .srt
                                </a>
                                <button className="btn btn-icon" onClick={() => srtInputRef.current?.click()}>
                                  Import .srt
                                </button>
                                <input
                                  ref={srtInputRef}
                                  type="file"
                                  accept=".srt,.vtt,.txt"
                                  hidden
                                  onChange={async (e) => {
                                    const file = e.target.files?.[0];
                                    if (!file || !activeProjectId) return;
                                    try {
                                      const text = await file.text();
                                      await importFramecapSrt(activeProjectId, text);
                                      const tl = await fetchProjectTimeline(activeProjectId);
                                      setActiveTimeline(tl);
                                      setStatusBanner(`Synced captions from ${file.name}`);
                                    } catch (err) {
                                      setStatusBanner(`SRT import failed: ${String(err)}`);
                                    } finally {
                                      e.target.value = "";
                                    }
                                  }}
                                />
                              </>
                            )}
                            <a
                              className="btn btn-icon"
                              href="/framecap"
                              target="_blank"
                              rel="noreferrer"
                              style={{ textDecoration: "none" }}
                            >
                              Framecap Studio
                            </a>
                          </div>
                        </div>
                        {(previewProps.captions || []).length === 0 ? (
                          <div style={{ fontSize: 11, color: "#94a3b8" }}>No caption segments on this timeline yet.</div>
                        ) : (
                          previewProps.captions.map((cap, idx) => (
                            <div key={idx} style={{ marginBottom: 6 }}>
                              <button
                                type="button"
                                onClick={() => {
                                  setCurrentSec(cap.start_sec);
                                  playerRef.current?.seekTo(Math.round(cap.start_sec * previewProps.fps));
                                }}
                                style={{
                                  fontSize: 9.5,
                                  fontFamily: "JetBrains Mono, monospace",
                                  color: "#38bdf8",
                                  background: "transparent",
                                  border: "none",
                                  padding: 0,
                                  cursor: "pointer",
                                }}
                                title="Jump playhead to caption"
                              >
                                {cap.start_sec.toFixed(2)}s → {cap.end_sec.toFixed(2)}s {cap.speaker ? `· ${cap.speaker}` : ""}
                              </button>
                              <input
                                className="input"
                                value={cap.text}
                                onChange={(e) => {
                                  if (!activeProjectId || !activeTimeline) return;
                                  const nextCaps = activeTimeline.captions.map((c, i) => (i === idx ? { ...c, text: e.target.value } : c));
                                  updateTimelineGlobal(activeProjectId, { captions: nextCaps }).then((r) => r.timeline && setActiveTimeline(r.timeline));
                                }}
                              />
                            </div>
                          ))
                        )}
                      </div>
                    </>
                  )}

                  {rightTab === "tweakpane" && (
                    <div className="card">
                      <TweakpanePanel
                        value={visualAdj}
                        onChange={(next) => {
                          setVisualAdj(next);
                          if (activeProjectId) {
                            updateTimelineGlobal(activeProjectId, { visual_adjustments: next }).catch(() => {});
                          }
                        }}
                      />
                    </div>
                  )}
                </div>
              </>
            )}
          </aside>
        </div>
      )}

      {/* Bottom Interactive Multi-Track NLE Timeline (Active in Edit NLE + Color Workspaces) */}
      {showTimelineWorkspace ? (
        <TimelineDock
          projectId={activeProjectId}
          clips={previewProps.clips}
          captions={previewProps.captions}
          durationSec={previewProps.duration_sec}
          currentSec={currentSec}
          fps={previewProps.fps}
          isPlaying={isPlaying}
          onTogglePlay={() => playerRef.current?.toggle()}
          selectedClipId={selectedClipId}
          onSelectClip={setSelectedClipId}
          onSeek={(sec) => {
            setCurrentSec(sec);
            playerRef.current?.seekTo(Math.round(sec * previewProps.fps));
          }}
          hasMusic={Boolean(musicPath || activeTimeline?.music_path)}
          hasCaptions={Boolean(previewProps.captions?.length)}
          vfxEnabled={visualAdj.enable3DVfx}
          onSplitClip={handleSplit}
          onTrimClip={handleTrimOptimistic}
          onDeleteClip={async (cid, ripple) => {
            if (!activeProjectId) return;
            const r = await deleteTimelineClip(activeProjectId, cid, ripple);
            if (r.timeline) setActiveTimeline(r.timeline);
          }}
          onAddTitleClip={async () => {
            if (!activeProjectId) return;
            const r = await addTimelineClip(activeProjectId, {
              track: "V2",
              start_sec: currentSec,
              duration_sec: 3.5,
              asset_kind: "synthetic",
              overlay: { title: "NEW SECTION TITLE", subtitle: "VERSAPYX STUDIO", opacity: 1, scale: 1 },
            });
            if (r.timeline) setActiveTimeline(r.timeline);
          }}
          onUndo={async () => {
            if (!activeProjectId) return;
            const r = await undoTimeline(activeProjectId);
            if (r.timeline) setActiveTimeline(r.timeline);
          }}
          onRedo={async () => {
            if (!activeProjectId) return;
            const r = await redoTimeline(activeProjectId);
            if (r.timeline) setActiveTimeline(r.timeline);
          }}
          markers={(activeTimeline as any)?.markers || []}
          onAddMarker={async (sec) => {
            if (!activeProjectId) return;
            const cur = ((activeTimeline as any)?.markers || []) as number[];
            const next = [...cur, sec];
            const r = await updateTimelineGlobal(activeProjectId, { markers: next });
            if (r.timeline) setActiveTimeline(r.timeline);
          }}
        />
      ) : (
        <div />
      )}

      <AntigravityModal
        open={antigravityOpen}
        onClose={() => setAntigravityOpen(false)}
        wsConnected={wsConnected}
        mcpConfig={mcpMeta.mcp_config}
        mcpCommand={mcpMeta.mcp_command}
        mcpTools={mcpMeta.mcp_tools}
        totalSkills={mcpMeta.total_skills}
        recentEvents={mcpMeta.recent_events}
        onRunPrompt={handleRunCopilot}
        initialTab={antigravityTab}
      />
    </div>
  );
}
