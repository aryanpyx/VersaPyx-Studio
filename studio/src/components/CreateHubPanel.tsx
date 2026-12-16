import React, { useState } from "react";
import { Clapperboard, Film, Globe, Layers, Mic, Music, Sparkles, Wand2 } from "lucide-react";
import { EditingPreset } from "../api";

interface CreateHubPanelProps {
  prompt: string;
  scriptText: string;
  selectedPreset: string;
  aspectRatio: "16:9" | "9:16" | "1:1";
  resolution: string;
  fps: 24 | 30 | 60;
  durationSec: number;
  language: string;
  useBlender: boolean;
  presets: EditingPreset[];
  styleProfiles30: any[];
  musicPath: string | null;
  voiceoverPath: string | null;
  openverseQuery: string;
  openverseTracks: any[];
  onChangePrompt: (v: string) => void;
  onChangeScript: (v: string) => void;
  onSelectPreset: (id: string) => void;
  onChangeAspect: (v: "16:9" | "9:16" | "1:1") => void;
  onChangeResolution: (v: string) => void;
  onChangeFps: (v: 24 | 30 | 60) => void;
  onChangeDuration: (v: number) => void;
  onChangeLanguage: (v: string) => void;
  onChangeUseBlender: (v: boolean) => void;
  onChangeOpenverseQuery: (v: string) => void;
  onSearchOpenverse: () => void;
  onSelectMusic: (path: string | null) => void;
  onSynthVoice: () => void;
  onGenerate: () => void;
  planSummary?: {
    asset_count?: number;
    selected_skills?: string[];
    budget?: { est_time_sec?: number; est_disk_mb?: number; hardware_mode?: string; encoder?: string };
  } | null;
}

const TEMPLATES = [
  {
    id: "saas-product-demo",
    badge: "PRODUCT LAUNCH",
    title: "SaaS & Website Explainer",
    desc: "Clean UI zoom spotlights, lower thirds, and crisp corporate pacing",
    aspect: "16:9" as const,
    fps: 60 as const,
    dur: 35,
    prompt: "Create a modern SaaS product launch explainer highlighting UI screens, feature metrics, smooth motion typography, and an animated logo outro.",
    color: "#38bdf8",
  },
  {
    id: "hackathon-aftermovie",
    badge: "EVENT RECAP",
    title: "Hackathon & Event Film",
    desc: "Beat-synced montage moving from venue intro to builder demos & winners",
    aspect: "16:9" as const,
    fps: 30 as const,
    dur: 45,
    prompt: "Create a high-energy hackathon aftermovie synchronized to music beats with kinetic typography, builder close-ups, and winner celebration.",
    color: "#ff5e1a",
  },
  {
    id: "youtube-documentary",
    badge: "STORYTELLING",
    title: "Narrated Documentary",
    desc: "Measured pacing, ambient score, J/L cuts, and deep editorial clarity",
    aspect: "16:9" as const,
    fps: 24 as const,
    dur: 60,
    prompt: "Create an authoritative mini-documentary with voice narration, ducked cinematic score, smooth Ken Burns motion, and contextual lower thirds.",
    color: "#fbbf24",
  },
  {
    id: "instagram-reels",
    badge: "VIRAL VERTICAL",
    title: "9:16 Reels / Shorts Ad",
    desc: "Fast 0.7s hooks, bold popping captions, and vertical safe-zone framing",
    aspect: "9:16" as const,
    fps: 60 as const,
    dur: 25,
    prompt: "Create a fast-paced 9:16 vertical Reel with a 2-second visual hook, bold kinetic keywords, high contrast grade, and energetic beat cuts.",
    color: "#a855f7",
  },
  {
    id: "modern-tech-launch",
    badge: "3D + BLENDER",
    title: "3D Keynote & Hardware",
    desc: "Blender 3D metallic title extrusion + Three.Quarks embers + dark luxury LUT",
    aspect: "16:9" as const,
    fps: 60 as const,
    dur: 30,
    prompt: "Create a sleek dark-luxury technology keynote film with 3D extruded titles, particle light sweeps, and futuristic synth pacing.",
    color: "#34d399",
  },
  {
    id: "educational-explainer",
    badge: "MANIM + CHARTS",
    title: "Educational Visual Essay",
    desc: "Diagrammatic pacing, Manim math bars, and crisp highlighted subtitles",
    aspect: "16:9" as const,
    fps: 30 as const,
    dur: 40,
    prompt: "Create a clear educational explainer breaking complex ideas into structured animated chapters with Manim data callouts and subtitles.",
    color: "#60a5fa",
  },
  {
    id: "podcast-highlights",
    badge: "CREATOR VOICE",
    title: "Podcast Highlight Clip",
    desc: "Speaker-focused vertical crop, karaoke word captions, -14 LUFS voice cleanup",
    aspect: "9:16" as const,
    fps: 30 as const,
    dur: 30,
    prompt: "Cut a punchy podcast highlight clip featuring bold speaker captions, face-centered vertical framing, and clean studio dialogue compression.",
    color: "#f472b6",
  },
  {
    id: "high-energy-music-montage",
    badge: "BEAT SYNC",
    title: "Beat-Matched Showreel",
    desc: "Whip-pans, zoom punches, and optical cuts locked strictly to Librosa BPM",
    aspect: "16:9" as const,
    fps: 60 as const,
    dur: 24,
    prompt: "Build an adrenaline music-driven highlight reel snapping every transition directly onto audio beat transients with teal and orange grading.",
    color: "#fb923c",
  },
];

export const CreateHubPanel: React.FC<CreateHubPanelProps> = (props) => {
  const [activeGenTab, setActiveGenTab] = useState<"templates" | "script" | "music">("templates");

  return (
    <div style={{ padding: 16, overflowY: "auto", height: "100%", display: "flex", flexDirection: "column", gap: 14 }}>
      {/* Hero Banner Strip */}
      <div
        style={{
          borderRadius: 12,
          padding: "16px 20px",
          background: "#19191b",
          border: "1px solid rgba(237,237,237,0.1)",
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          gap: 16,
        }}
      >
        <div>
          <div style={{ fontSize: 11, fontWeight: 500, color: "#38bdf8", letterSpacing: "0.04em" }}>
            AUTONOMOUS MULTI-ENGINE VIDEO SOFTWARE
          </div>
          <div style={{ fontSize: 20, fontWeight: 500, marginTop: 2, letterSpacing: "-0.02em" }}>
            Generate Full Videos, Then Refine Every Cut in the Built-In NLE
          </div>
          <div style={{ fontSize: 12, color: "#a1a1a6", marginTop: 4 }}>
            Pick a workflow below, add optional Hindi/Hinglish/English script &amp; music, and launch Remotion 4 + Blender 5.3 + FFmpeg NVENC.
          </div>
        </div>
        <button className="btn btn-primary" style={{ padding: "11px 18px", fontSize: 13 }} onClick={props.onGenerate}>
          <Sparkles size={15} /> Generate Full Video
        </button>
      </div>

      {/* Sub-Navigation Pills */}
      <div style={{ display: "flex", gap: 8, alignItems: "center" }}>
        {[
          ["templates", "1. Workflow Templates (8)", Clapperboard],
          ["script", "2. AI Voice & Script Studio", Mic],
          ["music", "3. Openverse CC Music & Specs", Music],
        ].map(([id, label, Icon]: any) => (
          <button
            key={id}
            className={`btn ${activeGenTab === id ? "btn-primary" : ""}`}
            onClick={() => setActiveGenTab(id)}
          >
            <Icon size={13} /> {label}
          </button>
        ))}
      </div>

      {activeGenTab === "templates" && (
        <div className="template-grid">
          {TEMPLATES.map((t) => {
            const isSel = props.selectedPreset === t.id;
            return (
              <button
                key={t.id}
                className={`template-card ${isSel ? "active" : ""}`}
                onClick={() => {
                  props.onSelectPreset(t.id);
                  props.onChangeAspect(t.aspect);
                  props.onChangeFps(t.fps);
                  props.onChangeDuration(t.dur);
                  props.onChangePrompt(t.prompt);
                  if (t.id === "modern-tech-launch") props.onChangeUseBlender(true);
                }}
              >
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 6 }}>
                  <span style={{ fontSize: 10, fontWeight: 800, color: t.color, letterSpacing: "0.08em" }}>{t.badge}</span>
                  <span style={{ fontSize: 10, fontFamily: "JetBrains Mono, monospace", color: "#94a3b8" }}>
                    {t.aspect} · {t.fps}fps · {t.dur}s
                  </span>
                </div>
                <div style={{ fontSize: 13.5, fontWeight: 800, color: "#f8fafc", marginBottom: 4 }}>{t.title}</div>
                <div style={{ fontSize: 11, color: "#94a3b8", lineHeight: 1.4 }}>{t.desc}</div>
              </button>
            );
          })}
        </div>
      )}

      {activeGenTab === "script" && (
        <div className="card" style={{ marginBottom: 0 }}>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 8 }}>
            <strong style={{ fontSize: 12, display: "flex", alignItems: "center", gap: 6 }}>
              <Mic size={14} color="#34d399" /> LOCAL MULTILINGUAL VOICE ENGINE (KOKORO 82M / CHATTERBOX V3)
            </strong>
            <select
              className="select"
              style={{ width: 210 }}
              value={props.language}
              onChange={(e) => props.onChangeLanguage(e.target.value)}
            >
              <option value="en">English (Kokoro Local)</option>
              <option value="hi">Hindi (Chatterbox V3 Local)</option>
              <option value="hinglish">Hinglish (Mixed Indie Local)</option>
            </select>
          </div>
          <textarea
            className="textarea"
            rows={5}
            value={props.scriptText}
            onChange={(e) => props.onChangeScript(e.target.value)}
            placeholder="Write your narration script (supports English, Hindi Devanagari, and Hinglish; use '# Chapter' headings for multi-chapter pacing)..."
          />
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginTop: 10 }}>
            <span style={{ fontSize: 11, color: props.voiceoverPath ? "#34d399" : "#94a3b8" }}>
              {props.voiceoverPath ? `Voiceover Locked: ${props.voiceoverPath.split(/[\\/]/).pop()}` : "Auto-synced to captions when synthesized."}
            </span>
            <button className="btn btn-primary" disabled={!props.scriptText.trim()} onClick={props.onSynthVoice}>
              <Sparkles size={13} /> Synthesize Local AI Narration
            </button>
          </div>
        </div>
      )}

      {activeGenTab === "music" && (
        <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 12 }}>
          <div className="card" style={{ marginBottom: 0 }}>
            <strong style={{ fontSize: 12, display: "flex", alignItems: "center", gap: 6, marginBottom: 8 }}>
              <Music size={14} color="#fbbf24" /> OPENVERSE CC0 / CC-BY MUSIC DISCOVERY
            </strong>
            <div style={{ display: "flex", gap: 8, marginBottom: 8 }}>
              <input
                className="input"
                value={props.openverseQuery}
                onChange={(e) => props.onChangeOpenverseQuery(e.target.value)}
                placeholder="Search vibe (e.g. upbeat synth, ambient documentary)..."
              />
              <button className="btn" onClick={props.onSearchOpenverse}>
                Search
              </button>
            </div>
            <div style={{ maxHeight: 170, overflowY: "auto" }}>
              {props.openverseTracks.length === 0 ? (
                <div style={{ fontSize: 11, color: "#94a3b8" }}>Leave blank for automatic procedural CC0 soundtrack matched to preset BPM.</div>
              ) : (
                props.openverseTracks.map((t: any, idx: number) => (
                  <div
                    key={t.id || idx}
                    role="button"
                    tabIndex={0}
                    onClick={() => props.onSelectMusic(t.url || null)}
                    onKeyDown={(e) => {
                      if (e.key === "Enter" || e.key === " ") {
                        e.preventDefault();
                        props.onSelectMusic(t.url || null);
                      }
                    }}
                    style={{
                      padding: 7,
                      marginBottom: 6,
                      borderRadius: 8,
                      cursor: "pointer",
                      background: props.musicPath === t.url ? "rgba(56,189,248,0.16)" : "var(--bg-input)",
                      border: `1px solid ${props.musicPath === t.url ? "var(--accent-cyan)" : "var(--border-subtle)"}`,
                      fontSize: 11,
                    }}
                  >
                    <strong>{t.title}</strong> <span style={{ color: "var(--accent-emerald)" }}>({t.license})</span> — {t.creator}
                  </div>
                ))
              )}
            </div>
          </div>

          <div className="card" style={{ marginBottom: 0 }}>
            <strong style={{ fontSize: 12, display: "flex", alignItems: "center", gap: 6, marginBottom: 8 }}>
              <Layers size={14} color="#a855f7" /> ENGINE OPTIONS &amp; 50 STYLE PROFILES
            </strong>
            <div style={{ marginBottom: 8 }}>
              <div style={{ fontSize: 10, color: "#94a3b8", marginBottom: 4 }}>ACTIVE PRESET / STYLE PROFILE (50)</div>
              <select className="select" value={props.selectedPreset} onChange={(e) => props.onSelectPreset(e.target.value)}>
                <optgroup label="20 Base Production Presets">
                  {props.presets.map((p) => (
                    <option key={p.id} value={p.id}>{p.name} ({p.category})</option>
                  ))}
                </optgroup>
                {props.styleProfiles30.length > 0 && (
                  <optgroup label="30 Editorial Style Profiles">
                    {props.styleProfiles30.map((s) => (
                      <option key={s.id} value={s.id}>{s.name} ({s.category})</option>
                    ))}
                  </optgroup>
                )}
              </select>
            </div>
            <label style={{ display: "flex", alignItems: "center", gap: 8, fontSize: 12, cursor: "pointer", padding: "7px 10px", background: "#080a12", borderRadius: 8, border: "1px solid rgba(148,163,184,0.14)" }}>
              <input type="checkbox" checked={props.useBlender} onChange={(e) => props.onChangeUseBlender(e.target.checked)} />
              Enable Blender 5.3 3D Extruded Title Stings
            </label>
          </div>
        </div>
      )}

      {/* Prompt Director Card Always Visible at Bottom of Create Hub */}
      <div className="card" style={{ marginBottom: 0 }}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 8, marginBottom: 8 }}>
          <strong style={{ fontSize: 12, display: "flex", alignItems: "center", gap: 6 }}>
            <Wand2 size={14} color="#ff5e1a" /> CREATIVE PROMPT BRIEF &amp; OUTPUT SPEC
          </strong>
          <div style={{ display: "flex", gap: 6, alignItems: "center", flexWrap: "wrap", fontSize: 11, color: "#94a3b8" }}>
            <Film size={12} />
            <select
              className="select"
              style={{ width: 92, padding: "4px 6px", fontSize: 11 }}
              value={props.aspectRatio}
              onChange={(e) => props.onChangeAspect(e.target.value as "16:9" | "9:16" | "1:1")}
            >
              <option value="16:9">16:9 Wide</option>
              <option value="9:16">9:16 Reel</option>
              <option value="1:1">1:1 Sq</option>
            </select>
            <Globe size={12} />
            <select
              className="select"
              style={{ width: 78, padding: "4px 6px", fontSize: 11 }}
              value={props.resolution}
              onChange={(e) => props.onChangeResolution(e.target.value)}
            >
              <option value="720p">720p</option>
              <option value="1080p">1080p</option>
              <option value="1440p">1440p</option>
              <option value="4k">4K</option>
            </select>
            <select
              className="select"
              style={{ width: 76, padding: "4px 6px", fontSize: 11 }}
              value={props.fps}
              onChange={(e) => props.onChangeFps(Number(e.target.value) as 24 | 30 | 60)}
            >
              <option value={24}>24 fps</option>
              <option value={30}>30 fps</option>
              <option value={60}>60 fps</option>
            </select>
            <input
              className="input"
              type="number"
              min={5}
              max={600}
              title="Target Duration (seconds)"
              style={{ width: 68, padding: "4px 6px", fontSize: 11 }}
              value={props.durationSec}
              onChange={(e) => props.onChangeDuration(Math.max(5, Number(e.target.value) || 30))}
            />
            <span>sec</span>
            <label style={{ display: "inline-flex", alignItems: "center", gap: 4, cursor: "pointer", padding: "3px 7px", borderRadius: 6, background: "#080a12", border: "1px solid rgba(148,163,184,0.14)" }}>
              <input type="checkbox" checked={props.useBlender} onChange={(e) => props.onChangeUseBlender(e.target.checked)} />
              3D
            </label>
          </div>
        </div>
        <textarea
          className="textarea"
          rows={3}
          value={props.prompt}
          onChange={(e) => props.onChangePrompt(e.target.value)}
          placeholder="Describe your video story, target audience, visual style, captions, and music vibe..."
        />
        {props.planSummary && (
          <div style={{ marginTop: 8, fontSize: 11, color: "var(--text-muted)", display: "flex", justifyContent: "space-between", flexWrap: "wrap", gap: 8 }}>
            <span>
              Auto-routed skills: <strong>{(props.planSummary.selected_skills || []).slice(0, 5).join(", ") || "core pipeline"}</strong>
            </span>
            {props.planSummary.budget && (
              <span>
                Est. {props.planSummary.budget.est_time_sec}s · ~{props.planSummary.budget.est_disk_mb}MB · {props.planSummary.budget.encoder}
              </span>
            )}
          </div>
        )}
      </div>
    </div>
  );
};
