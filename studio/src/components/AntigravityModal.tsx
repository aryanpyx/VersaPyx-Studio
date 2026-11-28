import React, { useState } from "react";
import { Bot, Check, Copy, Terminal, X, Zap } from "lucide-react";

interface AntigravityModalProps {
  open: boolean;
  onClose: () => void;
  wsConnected: boolean;
  mcpConfig: Record<string, unknown>;
  mcpCommand: string;
  recentEvents: Array<{ type?: string; summary?: string; source?: string }>;
  onRunPrompt: (instruction: string) => void;
}

export const AntigravityModal: React.FC<AntigravityModalProps> = ({
  open,
  onClose,
  wsConnected,
  mcpConfig,
  mcpCommand,
  recentEvents,
  onRunPrompt,
}) => {
  const [copied, setCopied] = useState(false);
  const [quickCmd, setQuickCmd] = useState("apply teal and orange lut");

  if (!open) return null;

  const cfgText = JSON.stringify(mcpConfig, null, 2);

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(cfgText);
      setCopied(true);
      setTimeout(() => setCopied(false), 1800);
    } catch {}
  };

  return (
    <div className="modal-backdrop" onClick={onClose}>
      <div className="modal-card" onClick={(e) => e.stopPropagation()}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 14 }}>
          <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
            <div
              style={{
                width: 34,
                height: 34,
                borderRadius: 10,
                background: "linear-gradient(135deg, #8b5cf6, #38bdf8)",
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
              }}
            >
              <Bot size={18} color="#fff" />
            </div>
            <div>
              <div style={{ fontSize: 15, fontWeight: 800 }}>Connect Antigravity (Live MCP Bridge)</div>
              <div style={{ fontSize: 11, color: wsConnected ? "#34d399" : "#fbbf24" }}>
                {wsConnected
                  ? "Live Studio WebSocket Active · Changes from Antigravity appear immediately"
                  : "Start Studio Backend to enable live WebSocket sync"}
              </div>
            </div>
          </div>
          <button className="btn btn-icon" onClick={onClose}>
            <X size={15} />
          </button>
        </div>

        <div className="card">
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 6 }}>
            <strong style={{ fontSize: 11, color: "#38bdf8" }}>1. ANTIGRAVITY MCP CONFIG (.mcp.json / mcp_config.json)</strong>
            <button className="btn btn-icon" onClick={handleCopy}>
              {copied ? <Check size={12} color="#34d399" /> : <Copy size={12} />} {copied ? "Copied!" : "Copy Config"}
            </button>
          </div>
          <pre
            style={{
              margin: 0,
              padding: 10,
              borderRadius: 8,
              background: "#05070c",
              border: "1px solid rgba(148,163,184,0.16)",
              fontSize: 11,
              fontFamily: "JetBrains Mono, monospace",
              color: "#e2e8f0",
              overflowX: "auto",
            }}
          >
            {cfgText || `{\n  "mcpServers": {\n    "versapyx-studio": {\n      "command": "${mcpCommand}"\n    }\n  }\n}`}
          </pre>
        </div>

        <div className="card">
          <strong style={{ fontSize: 11, color: "#c084fc", display: "flex", alignItems: "center", gap: 6, marginBottom: 6 }}>
            <Terminal size={13} /> 2. AVAILABLE MCP TOOLS FOR ANTIGRAVITY (16 LIVE TOOLS)
          </strong>
          <div style={{ display: "flex", flexWrap: "wrap", gap: 6 }}>
            {[
              "studio_status",
              "generate_full_video",
              "clip_youtube_shorts",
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
              "run_skill (205)",
            ].map((t) => (
              <span
                key={t}
                style={{
                  fontSize: 10.5,
                  fontFamily: "JetBrains Mono, monospace",
                  padding: "3px 8px",
                  borderRadius: 6,
                  background: "#080b13",
                  border: "1px solid rgba(139,92,246,0.3)",
                  color: "#ddd6fe",
                }}
              >
                {t}
              </span>
            ))}
          </div>
        </div>

        <div className="card">
          <strong style={{ fontSize: 11, color: "#34d399", display: "flex", alignItems: "center", gap: 6, marginBottom: 6 }}>
            <Zap size={13} /> 3. TRY AN INSTANT IN-APP EDIT COMMAND
          </strong>
          <div style={{ display: "flex", gap: 8 }}>
            <input
              className="input"
              value={quickCmd}
              onChange={(e) => setQuickCmd(e.target.value)}
              placeholder="e.g. split at 4.5s, speed 1.25x, switch to 9:16, lower third: 'Keynote'"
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
        </div>

        {recentEvents.length > 0 && (
          <div className="card" style={{ marginBottom: 0 }}>
            <div style={{ fontSize: 10, fontWeight: 700, color: "#94a3b8", marginBottom: 6 }}>RECENT ANTIGRAVITY / STUDIO SYNC EVENTS</div>
            {recentEvents.slice(-5).reverse().map((ev, i) => (
              <div key={i} style={{ fontSize: 11, color: "#cbd5e1", padding: "3px 0", borderBottom: "1px solid rgba(148,163,184,0.08)" }}>
                <span style={{ color: "#38bdf8", fontFamily: "JetBrains Mono, monospace" }}>[{ev.source || "sync"}]</span>{" "}
                {ev.summary || ev.type}
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};
