import React, { useEffect, useMemo, useState } from "react";
import { Activity, Bot, Check, Copy, Cpu, Download, Play, Search, Terminal, X, Zap } from "lucide-react";
import {
  fetchAntigravityStatus,
  fetchSkills,
  fetchSystemCapabilities,
  runStudioSkill,
  testAntigravityMcp,
} from "../api";

interface AntigravityModalProps {
  open: boolean;
  onClose: () => void;
  wsConnected: boolean;
  mcpConfig: Record<string, unknown>;
  mcpCommand: string;
  mcpTools?: string[];
  totalSkills?: number;
  recentEvents: Array<{ type?: string; summary?: string; source?: string }>;
  onRunPrompt: (instruction: string) => void;
  initialTab?: "connect" | "copilot" | "skills";
}

const DEFAULT_MCP_TOOLS = [
  "studio_status",
  "list_projects_and_media",
  "list_presets_and_skills",
  "run_skill",
  "generate_full_video",
  "clip_youtube_shorts",
  "ytdlp_media_tool",
  "autoclip_video_tool",
  "postiz_social_publish",
  "import_video_to_nle",
  "timeline_inspect",
  "timeline_split_clip",
  "timeline_trim_clip",
  "timeline_update_clip",
  "timeline_add_clip",
  "timeline_delete_clip",
  "timeline_natural_edit",
  "timeline_undo_redo",
  "render_edited_video",
];

const QUICK_MACROS = [
  "switch to 9:16 vertical",
  "teal and orange look",
  "whip pan transition",
  "split clip at 4.0s",
  "speed 1.25x",
  'lower third: "Key Highlight"',
  "undo",
];

export const AntigravityModal: React.FC<AntigravityModalProps> = ({
  open,
  onClose,
  wsConnected,
  mcpConfig,
  mcpCommand,
  mcpTools,
  totalSkills = 212,
  recentEvents,
  onRunPrompt,
  initialTab = "connect",
}) => {
  const [tab, setTab] = useState<"connect" | "copilot" | "skills">(initialTab);
  const [copied, setCopied] = useState(false);
  const [quickCmd, setQuickCmd] = useState("apply teal and orange lut");
  const [agStatus, setAgStatus] = useState<any | null>(null);
  const [mcpTestResult, setMcpTestResult] = useState<any | null>(null);
  const [testingMcp, setTestingMcp] = useState(false);
  const [skillsList, setSkillsList] = useState<any[]>([]);
  const [skillQuery, setSkillQuery] = useState("");
  const [selectedSkillId, setSelectedSkillId] = useState("yt-dlp");
  const [skillParamsJson, setSkillParamsJson] = useState('{"action": "probe"}');
  const [skillOutput, setSkillOutput] = useState<any | null>(null);
  const [runningSkill, setRunningSkill] = useState(false);
  const [caps, setCaps] = useState<any | null>(null);

  useEffect(() => {
    setTab(initialTab);
  }, [initialTab, open]);

  useEffect(() => {
    if (!open) return;
    fetchAntigravityStatus().then(setAgStatus).catch(() => {});
    fetchSkills().then((r) => setSkillsList(r.skills || [])).catch(() => {});
    fetchSystemCapabilities().then(setCaps).catch(() => {});
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") onClose();
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [open, onClose]);

  const filteredSkills = useMemo(() => {
    const q = skillQuery.trim().toLowerCase();
    const list = q
      ? skillsList.filter(
          (s) =>
            String(s.id || "").toLowerCase().includes(q) ||
            String(s.category || "").toLowerCase().includes(q) ||
            String(s.description || "").toLowerCase().includes(q)
        )
      : skillsList;
    return list.slice(0, 60);
  }, [skillsList, skillQuery]);

  if (!open) return null;

  const toolList =
    agStatus?.mcp_tools?.length > 0
      ? (agStatus.mcp_tools as string[])
      : mcpTools && mcpTools.length > 0
      ? mcpTools
      : DEFAULT_MCP_TOOLS;
  const resolvedSkillsCount = agStatus?.total_skills || totalSkills || 212;
  const effectiveCfg =
    agStatus?.global_mcp_config && Object.keys(agStatus.global_mcp_config).length > 0
      ? agStatus.global_mcp_config
      : mcpConfig && Object.keys(mcpConfig).length > 0
      ? mcpConfig
      : { mcpServers: { "versapyx-studio": { command: mcpCommand || "python", args: ["-m", "engine.mcp_server"] } } };
  const cfgText = JSON.stringify(effectiveCfg, null, 2);

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(cfgText);
      setCopied(true);
      setTimeout(() => setCopied(false), 1800);
    } catch {}
  };

  const handleDownloadCfg = () => {
    const blob = new Blob([cfgText], { type: "application/json" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = "mcp_config.json";
    a.click();
    URL.revokeObjectURL(a.href);
  };

  return (
    <div className="modal-backdrop" role="dialog" aria-modal="true" aria-label="Antigravity MCP & Skills Explorer" onClick={onClose}>
      <div className="modal-card" style={{ width: "min(860px, 100%)" }} onClick={(e) => e.stopPropagation()}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 12 }}>
          <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
            <div
              style={{
                width: 34,
                height: 34,
                borderRadius: 9,
                background: "#232325",
                border: "1px solid rgba(56,189,248,0.45)",
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
              }}
            >
              <Bot size={18} color="#38bdf8" />
            </div>
            <div>
              <div style={{ fontSize: 15, fontWeight: 600 }}>Antigravity IDE &amp; Software Control Center</div>
              <div style={{ fontSize: 11, color: wsConnected ? "#4cc38a" : "#fbbf24" }}>
                {wsConnected
                  ? "Live WebSocket Sync Active · Edits from Antigravity update timeline immediately"
                  : "Start Studio Backend to enable live WebSocket sync"}
              </div>
            </div>
          </div>
          <button className="btn btn-icon" onClick={onClose}>
            <X size={15} />
          </button>
        </div>

        {/* 3 Mode Tabs */}
        <div style={{ display: "flex", gap: 6, marginBottom: 12 }}>
          {[
            ["connect", "1. Connect & MCP Self-Test"],
            ["copilot", "2. Agent Copilot & Events"],
            ["skills", `3. Skills (${resolvedSkillsCount}) & Engines`],
          ].map(([id, label]) => (
            <button
              key={id}
              className={`btn ${tab === id ? "btn-primary" : ""}`}
              onClick={() => setTab(id as "connect" | "copilot" | "skills")}
            >
              {label}
            </button>
          ))}
        </div>

        {tab === "connect" && (
          <>
            <div className="card">
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 8, marginBottom: 8 }}>
                <strong style={{ fontSize: 11, color: "#38bdf8" }}>1. ANTIGRAVITY MCP CONFIG (.mcp.json / mcp_config.json)</strong>
                <div style={{ display: "flex", gap: 6, flexWrap: "wrap" }}>
                  <button
                    className="btn btn-primary btn-icon"
                    disabled={testingMcp}
                    onClick={async () => {
                      setTestingMcp(true);
                      try {
                        const res = await testAntigravityMcp();
                        setMcpTestResult(res);
                      } catch (err) {
                        setMcpTestResult({ ok: false, error: String(err) });
                      } finally {
                        setTestingMcp(false);
                      }
                    }}
                  >
                    <Activity size={12} /> {testingMcp ? "Testing MCP..." : "Run Live MCP Self-Test"}
                  </button>
                  <button className="btn btn-icon" onClick={handleCopy}>
                    {copied ? <Check size={12} color="#4cc38a" /> : <Copy size={12} />} {copied ? "Copied" : "Copy Config"}
                  </button>
                  <button className="btn btn-icon" onClick={handleDownloadCfg}>
                    <Download size={12} /> Save JSON
                  </button>
                </div>
              </div>

              {mcpTestResult && (
                <div
                  style={{
                    marginBottom: 8,
                    padding: "7px 10px",
                    borderRadius: 8,
                    background: mcpTestResult.ok ? "rgba(76, 195, 138, 0.12)" : "rgba(239, 68, 68, 0.12)",
                    border: `1px solid ${mcpTestResult.ok ? "rgba(76, 195, 138, 0.4)" : "rgba(239, 68, 68, 0.4)"}`,
                    fontSize: 11.5,
                    color: mcpTestResult.ok ? "#4cc38a" : "#fca5a5",
                  }}
                >
                  {mcpTestResult.ok
                    ? `MCP Handshake Verified · ${mcpTestResult.tool_count} Tools · ${mcpTestResult.skill_count} Skills · ${mcpTestResult.latency_ms}ms (${mcpTestResult.hardware || "CPU"})`
                    : `MCP Self-Test Failed: ${mcpTestResult.error || "Unknown error"}`}
                </div>
              )}

              <pre
                style={{
                  margin: 0,
                  padding: 10,
                  borderRadius: 8,
                  background: "#080a12",
                  border: "1px solid rgba(237,237,237,0.08)",
                  fontSize: 11,
                  fontFamily: "JetBrains Mono, monospace",
                  color: "#ededed",
                  overflowX: "auto",
                }}
              >
                {cfgText}
              </pre>
            </div>

            <div className="card" style={{ marginBottom: 0 }}>
              <strong style={{ fontSize: 11, color: "#cbd5e1", display: "flex", alignItems: "center", gap: 6, marginBottom: 6 }}>
                <Terminal size={13} /> 2. AVAILABLE MCP TOOLS FOR ANTIGRAVITY ({toolList.length} LIVE TOOLS · {resolvedSkillsCount} SKILLS)
              </strong>
              <div style={{ display: "flex", flexWrap: "wrap", gap: 6 }}>
                {toolList.map((t) => (
                  <span
                    key={t}
                    style={{
                      fontSize: 10.5,
                      fontFamily: "JetBrains Mono, monospace",
                      padding: "3px 8px",
                      borderRadius: 6,
                      background: "#080b13",
                      border: "1px solid rgba(56,189,248,0.28)",
                      color: "#e2e8f0",
                    }}
                  >
                    {t === "run_skill" ? `run_skill (${resolvedSkillsCount})` : t}
                  </span>
                ))}
              </div>
            </div>
          </>
        )}

        {tab === "copilot" && (
          <>
            <div className="card">
              <strong style={{ fontSize: 11, color: "#4cc38a", display: "flex", alignItems: "center", gap: 6, marginBottom: 8 }}>
                <Zap size={13} /> IN-APP TIMELINE COMMAND &amp; QUICK MACROS
              </strong>
              <div style={{ display: "flex", gap: 8, marginBottom: 8 }}>
                <input
                  className="input"
                  value={quickCmd}
                  onChange={(e) => setQuickCmd(e.target.value)}
                  onKeyDown={(e) => {
                    if (e.key === "Enter") {
                      onRunPrompt(quickCmd);
                      onClose();
                    }
                  }}
                  placeholder="e.g. split at 4.5s, speed 1.25x, whip pan transition, mute, switch to 9:16..."
                />
                <button
                  className="btn btn-primary"
                  onClick={() => {
                    onRunPrompt(quickCmd);
                    onClose();
                  }}
                >
                  Execute on Timeline
                </button>
              </div>
              <div style={{ display: "flex", flexWrap: "wrap", gap: 6 }}>
                {QUICK_MACROS.map((m) => (
                  <button
                    key={m}
                    className="btn btn-icon"
                    onClick={() => {
                      setQuickCmd(m);
                      onRunPrompt(m);
                    }}
                  >
                    {m}
                  </button>
                ))}
              </div>
            </div>

            <div className="card" style={{ marginBottom: 0 }}>
              <div style={{ fontSize: 10, fontWeight: 600, color: "#94a3b8", marginBottom: 6 }}>
                RECENT ANTIGRAVITY / STUDIO SYNC EVENTS ({recentEvents.length})
              </div>
              {recentEvents.length === 0 ? (
                <div style={{ fontSize: 11, color: "#85858b" }}>No sync events logged in this session yet.</div>
              ) : (
                recentEvents
                  .slice(-8)
                  .reverse()
                  .map((ev, i) => (
                    <div key={i} style={{ fontSize: 11, color: "#cbd5e1", padding: "4px 0", borderBottom: "1px solid rgba(237,237,237,0.06)" }}>
                      <strong style={{ color: "#38bdf8" }}>{ev.type || "event"}</strong>: {ev.summary || ev.source || "Updated"}
                    </div>
                  ))
              )}
            </div>
          </>
        )}

        {tab === "skills" && (
          <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 10 }}>
            <div className="card" style={{ marginBottom: 0, display: "flex", flexDirection: "column", gap: 8 }}>
              <div style={{ display: "flex", alignItems: "center", gap: 6 }}>
                <Search size={13} color="#38bdf8" />
                <input
                  className="input"
                  value={skillQuery}
                  onChange={(e) => setSkillQuery(e.target.value)}
                  placeholder={`Search ${resolvedSkillsCount} skills (yt-dlp, autoclip, postiz, blender, zonos)...`}
                />
              </div>
              <div style={{ maxHeight: 200, overflowY: "auto", display: "flex", flexDirection: "column", gap: 4 }}>
                {filteredSkills.map((s) => (
                  <button
                    key={s.id}
                    type="button"
                    className={`btn btn-icon ${selectedSkillId === s.id ? "btn-primary" : ""}`}
                    style={{ justifyContent: "space-between", textAlign: "left" }}
                    onClick={() => setSelectedSkillId(s.id)}
                  >
                    <span>{s.id}</span>
                    <span style={{ opacity: 0.7, fontSize: 10 }}>{s.category || s.origin}</span>
                  </button>
                ))}
              </div>
              <div style={{ fontSize: 10, color: "#94a3b8" }}>PARAMS JSON ({selectedSkillId})</div>
              <textarea
                className="textarea"
                rows={2}
                value={skillParamsJson}
                onChange={(e) => setSkillParamsJson(e.target.value)}
              />
              <button
                className="btn btn-primary"
                disabled={runningSkill}
                onClick={async () => {
                  setRunningSkill(true);
                  try {
                    const parsed = JSON.parse(skillParamsJson || "{}");
                    const res = await runStudioSkill(selectedSkillId, parsed);
                    setSkillOutput(res);
                  } catch (err) {
                    setSkillOutput({ error: String(err) });
                  } finally {
                    setRunningSkill(false);
                  }
                }}
              >
                <Play size={12} /> {runningSkill ? "Executing..." : `Run Skill: ${selectedSkillId}`}
              </button>
              {skillOutput && (
                <pre style={{ margin: 0, maxHeight: 130, overflow: "auto", padding: 8, background: "#080a12", borderRadius: 6, fontSize: 10.5, color: "#e2e8f0" }}>
                  {JSON.stringify(skillOutput, null, 2)}
                </pre>
              )}
            </div>

            <div className="card" style={{ marginBottom: 0, display: "flex", flexDirection: "column", gap: 8 }}>
              <strong style={{ fontSize: 11.5, color: "#ededed", display: "flex", alignItems: "center", gap: 6 }}>
                <Cpu size={13} color="#4cc38a" /> SOFTWARE ENGINES &amp; CAPABILITIES
              </strong>
              <div style={{ fontSize: 11, color: "#94a3b8" }}>
                Presets: {caps?.presets_count ?? 20} Base + {caps?.style_profiles_count ?? 30} Styles · LUTs: {caps?.color_presets_count ?? 8} · Exe:{" "}
                <code>{caps?.software?.desktop_exe ? "VersaPyxStudio.exe" : "dev-server"}</code>
              </div>
              <div style={{ maxHeight: 330, overflowY: "auto", display: "grid", gridTemplateColumns: "1fr 1fr", gap: 6 }}>
                {Object.entries(caps?.tools || {}).map(([name, info]: [string, any]) => (
                  <div
                    key={name}
                    style={{
                      padding: "6px 8px",
                      borderRadius: 8,
                      background: "#141415",
                      border: `1px solid ${info?.installed ? "rgba(76,195,138,0.28)" : "rgba(237,237,237,0.08)"}`,
                      fontSize: 10.5,
                    }}
                  >
                    <div style={{ fontWeight: 500, color: info?.installed ? "#4cc38a" : "#94a3b8" }}>
                      {name} {info?.version ? `v${info.version}` : ""}
                    </div>
                    <div style={{ fontSize: 9.5, color: "#85858b" }}>{info?.installed ? "Ready" : "Optional / Off"}</div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};
