import React, { useEffect, useMemo, useState } from "react";
import {
  Activity,
  Bot,
  CheckCircle2,
  Cpu,
  History,
  KeyRound,
  Layers,
  Play,
  Plus,
  RefreshCw,
  RotateCcw,
  Settings,
  ShieldAlert,
  Square,
  Trash2,
  Workflow,
  XCircle,
} from "lucide-react";
import {
  cancelJob,
  deleteWorkflow,
  fetchApprovals,
  fetchExecutionLogs,
  fetchJobs,
  fetchMemorySummary,
  fetchMetrics,
  fetchSettings,
  fetchSkills,
  fetchWorkflows,
  orchestrateInstruction,
  resolveApproval,
  retryJob,
  runStudioSkill,
  runWorkflow,
  savePostizConfig,
  saveSetting,
  saveWorkflow,
  toggleStudioSkill,
} from "../api";

interface StudioOpsPanelProps {
  activeProjectId: string | null;
  theme: "dark" | "light";
  onChangeTheme: (next: "dark" | "light") => void;
  onStatusMsg: (msg: string) => void;
  onMonitorJob: (jobId: string, label: string) => void;
}

export const StudioOpsPanel: React.FC<StudioOpsPanelProps> = ({
  activeProjectId,
  theme,
  onChangeTheme,
  onStatusMsg,
  onMonitorJob,
}) => {
  const [subtab, setSubtab] = useState<"workflows" | "orchestrator" | "skills" | "queue" | "history" | "settings">("workflows");
  const [workflows, setWorkflows] = useState<any[]>([]);
  const [wfName, setWfName] = useState("");
  const [wfDesc, setWfDesc] = useState("");
  const [wfMode, setWfMode] = useState<"sequential" | "parallel">("sequential");
  const [wfSteps, setWfSteps] = useState<Array<{ id: string; skill_id: string; paramsText: string }>>([
    { id: "step_1", skill_id: "filmcraft-resource-budgeting", paramsText: '{"duration_sec": 30, "resolution": "1080p"}' },
  ]);
  const [wfOutput, setWfOutput] = useState<any>(null);

  const [orchPrompt, setOrchPrompt] = useState("");
  const [orchResult, setOrchResult] = useState<any>(null);
  const [orchBusy, setOrchBusy] = useState(false);

  const [skills, setSkills] = useState<any[]>([]);
  const [skillQuery, setSkillQuery] = useState("");
  const [selectedSkill, setSelectedSkill] = useState<any>(null);
  const [skillParamsText, setSkillParamsText] = useState("{}");
  const [skillOutput, setSkillOutput] = useState<any>(null);

  const [jobs, setJobs] = useState<any[]>([]);
  const [metrics, setMetrics] = useState<any>(null);
  const [logs, setLogs] = useState<any[]>([]);
  const [memory, setMemory] = useState<any>(null);
  const [approvals, setApprovals] = useState<any[]>([]);
  const [prefs, setPrefs] = useState<Record<string, any>>({});

  const [postizUrl, setPostizUrl] = useState("https://api.postiz.com");
  const [postizKey, setPostizKey] = useState("");
  const [prefKey, setPrefKey] = useState("");
  const [prefVal, setPrefVal] = useState("");
  const [prefSecret, setPrefSecret] = useState(false);

  const refreshOps = async () => {
    try {
      const [wfR, skR, jbR, mtR, lgR, mmR, apR, stR] = await Promise.all([
        fetchWorkflows(),
        fetchSkills(),
        fetchJobs(40),
        fetchMetrics(),
        fetchExecutionLogs(60),
        fetchMemorySummary(),
        fetchApprovals(),
        fetchSettings(),
      ]);
      setWorkflows(wfR.workflows || []);
      setSkills(skR.skills || []);
      setJobs(jbR.jobs || []);
      setMetrics(mtR);
      setLogs(lgR.logs || []);
      setMemory(mmR);
      setApprovals(apR.approvals || []);
      const pMap = stR.preferences || {};
      setPrefs(pMap);
      if (typeof pMap["postiz.base_url"] === "string") setPostizUrl(pMap["postiz.base_url"]);
    } catch (err) {
      onStatusMsg(`Ops refresh warning: ${err instanceof Error ? err.message : String(err)}`);
    }
  };

  useEffect(() => {
    refreshOps();
  }, []);

  const filteredSkills = useMemo(() => {
    const q = skillQuery.trim().toLowerCase();
    if (!q) return skills;
    return skills.filter(
      (s) =>
        String(s.id || "").toLowerCase().includes(q) ||
        String(s.category || "").toLowerCase().includes(q) ||
        String(s.description || "").toLowerCase().includes(q)
    );
  }, [skills, skillQuery]);

  const handleSaveWorkflow = async () => {
    if (!wfName.trim() || wfSteps.length === 0) return;
    try {
      const parsedSteps = wfSteps.map((st, idx) => {
        let p: Record<string, unknown> = {};
        try {
          p = JSON.parse(st.paramsText || "{}");
        } catch {
          p = {};
        }
        return {
          id: st.id || `step_${idx + 1}`,
          skill_id: st.skill_id,
          mode: wfMode,
          depends_on: wfMode === "sequential" && idx > 0 ? [wfSteps[idx - 1].id || `step_${idx}`] : [],
          params: p,
        };
      });
      await saveWorkflow({ name: wfName.trim(), description: wfDesc.trim(), steps: parsedSteps });
      setWfName("");
      setWfDesc("");
      await refreshOps();
      onStatusMsg("Saved custom workflow pipeline to SQLite.");
    } catch (err) {
      onStatusMsg(`Workflow save failed: ${err instanceof Error ? err.message : String(err)}`);
    }
  };

  const handleRunWorkflow = async (wfId: string, asyncJob = false) => {
    try {
      const res = await runWorkflow(wfId, { project_id: activeProjectId || undefined, async_job: asyncJob });
      if (res.job_id) {
        onMonitorJob(res.job_id, `Workflow ${wfId}`);
        onStatusMsg(`Queued workflow job ${res.job_id}`);
      } else {
        setWfOutput(res);
        onStatusMsg(`Executed workflow '${wfId}' (${res.status}) in ${res.duration_ms}ms`);
      }
      await refreshOps();
    } catch (err) {
      onStatusMsg(`Workflow run failed: ${err instanceof Error ? err.message : String(err)}`);
    }
  };

  const handleRunOrchestrator = async (execute: boolean, explicitApprovalId?: string) => {
    if (!orchPrompt.trim()) return;
    setOrchBusy(true);
    try {
      const res = await orchestrateInstruction({
        instruction: orchPrompt.trim(),
        project_id: activeProjectId,
        approval_id: explicitApprovalId,
        execute,
      });
      setOrchResult(res);
      await refreshOps();
      onStatusMsg(`Orchestrator status: ${res.status}`);
    } catch (err) {
      onStatusMsg(`Orchestrator error: ${err instanceof Error ? err.message : String(err)}`);
    } finally {
      setOrchBusy(false);
    }
  };

  const handleExecuteSkill = async (skillId: string) => {
    let parsed: Record<string, unknown> = {};
    try {
      parsed = JSON.parse(skillParamsText || "{}");
    } catch {
      onStatusMsg("Invalid JSON parameters for skill execution.");
      return;
    }
    try {
      const res = await runStudioSkill(skillId, parsed);
      setSkillOutput(res);
      await refreshOps();
      onStatusMsg(`Skill '${skillId}' finished (${res.status || "ok"})`);
    } catch (err) {
      setSkillOutput({ error: err instanceof Error ? err.message : String(err) });
      onStatusMsg(`Skill blocked/failed: ${err instanceof Error ? err.message : String(err)}`);
    }
  };

  const counts = metrics?.counts || {};
  const hw = metrics?.hardware || {};

  return (
    <div style={{ padding: 14, overflowY: "auto", height: "100%", display: "flex", flexDirection: "column", gap: 12 }}>
      {/* Header & Subtab Strip */}
      <div className="card" style={{ marginBottom: 0, display: "flex", alignItems: "center", justifyContent: "space-between", flexWrap: "wrap", gap: 10 }}>
        <div className="nav-pills" role="tablist" aria-label="Studio Operations Views">
          {[
            ["workflows", "Workflow Builder", Workflow],
            ["orchestrator", "AI Orchestrator", Bot],
            ["skills", `Skills (${skills.length || 212})`, Layers],
            ["queue", `Queue & Perf (${counts.jobs_active || 0})`, Cpu],
            ["history", `Logs & Memory (${logs.length})`, History],
            ["settings", `Settings & Approvals (${counts.pending_approvals || 0})`, Settings],
          ].map(([id, label, Icon]: any) => (
            <button
              key={id}
              role="tab"
              aria-selected={subtab === id}
              className={`nav-pill ${subtab === id ? "active" : ""}`}
              onClick={() => setSubtab(id)}
            >
              <Icon size={13} /> {label}
            </button>
          ))}
        </div>
        <button className="btn" onClick={refreshOps} title="Refresh database telemetry">
          <RefreshCw size={13} /> Refresh
        </button>
      </div>

      {/* Subtab 1: Workflow Builder */}
      {subtab === "workflows" && (
        <div style={{ display: "grid", gridTemplateColumns: "1.1fr 0.9fr", gap: 12, alignItems: "start" }}>
          <div className="card" style={{ marginBottom: 0 }}>
            <strong style={{ fontSize: 13, display: "flex", alignItems: "center", gap: 6, marginBottom: 10 }}>
              <Workflow size={15} color="#38bdf8" /> Saved &amp; Template Workflows ({workflows.length})
            </strong>
            <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
              {workflows.map((wf) => (
                <div key={wf.workflow_id} className="card" style={{ marginBottom: 0, background: "var(--bg-void)" }}>
                  <div style={{ display: "flex", justifyContent: "space-between", gap: 8, alignItems: "center" }}>
                    <div>
                      <div style={{ fontWeight: 600, fontSize: 12.5 }}>{wf.name}</div>
                      <div style={{ fontSize: 11, color: "var(--text-muted)" }}>{wf.description || `${(wf.steps || []).length} steps`}</div>
                    </div>
                    <div style={{ display: "flex", gap: 5 }}>
                      <button className="btn btn-primary btn-icon" onClick={() => handleRunWorkflow(wf.workflow_id, false)}>
                        <Play size={11} /> Run
                      </button>
                      <button className="btn btn-icon" onClick={() => handleRunWorkflow(wf.workflow_id, true)} title="Run in background worker queue">
                        Queue
                      </button>
                      {!wf.is_template && (
                        <button
                          className="btn btn-danger btn-icon"
                          aria-label={`Delete workflow ${wf.name}`}
                          onClick={async () => {
                            await deleteWorkflow(wf.workflow_id);
                            await refreshOps();
                          }}
                        >
                          <Trash2 size={11} />
                        </button>
                      )}
                    </div>
                  </div>
                  <div style={{ marginTop: 6, display: "flex", gap: 6, flexWrap: "wrap" }}>
                    {(wf.steps || []).map((st: any) => (
                      <span
                        key={st.id}
                        style={{
                          fontSize: 10,
                          padding: "2px 7px",
                          borderRadius: 99,
                          background: "var(--bg-elevated)",
                          border: "1px solid var(--border-subtle)",
                        }}
                      >
                        {st.id}: {st.skill_id}
                      </span>
                    ))}
                  </div>
                </div>
              ))}
            </div>
            {wfOutput && (
              <div style={{ marginTop: 10 }}>
                <div style={{ fontSize: 11, fontWeight: 600, marginBottom: 4 }}>Last Workflow Result ({wfOutput.status} · {wfOutput.duration_ms}ms)</div>
                <pre style={{ fontSize: 10.5, background: "var(--bg-void)", padding: 10, borderRadius: 8, overflowX: "auto", maxHeight: 220 }}>
                  {JSON.stringify(wfOutput, null, 2)}
                </pre>
              </div>
            )}
          </div>

          <div className="card" style={{ marginBottom: 0 }}>
            <strong style={{ fontSize: 13, display: "flex", alignItems: "center", gap: 6, marginBottom: 10 }}>
              <Plus size={15} color="#4cc38a" /> Create Multi-Step DAG Workflow
            </strong>
            <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
              <input className="input" placeholder="Workflow name (e.g. Brand Promo Audit)" value={wfName} onChange={(e) => setWfName(e.target.value)} />
              <input className="input" placeholder="Description..." value={wfDesc} onChange={(e) => setWfDesc(e.target.value)} />
              <select className="select" value={wfMode} onChange={(e) => setWfMode(e.target.value as any)}>
                <option value="sequential">Sequential Execution (Chained)</option>
                <option value="parallel">Parallel Fan-Out (Hardware Worker Pool)</option>
              </select>
              {wfSteps.map((st, idx) => (
                <div key={idx} className="card" style={{ marginBottom: 0, background: "var(--bg-void)", padding: 8 }}>
                  <div style={{ display: "flex", gap: 6, marginBottom: 6 }}>
                    <input
                      className="input"
                      style={{ width: 95 }}
                      value={st.id}
                      onChange={(e) => setWfSteps((prev) => prev.map((x, i) => (i === idx ? { ...x, id: e.target.value } : x)))}
                    />
                    <select
                      className="select"
                      value={st.skill_id}
                      onChange={(e) => setWfSteps((prev) => prev.map((x, i) => (i === idx ? { ...x, skill_id: e.target.value } : x)))}
                    >
                      {(skills.length ? skills : [{ id: "filmcraft-resource-budgeting" }]).slice(0, 80).map((s) => (
                        <option key={s.id} value={s.id}>{s.id}</option>
                      ))}
                    </select>
                    <button
                      className="btn btn-icon btn-danger"
                      onClick={() => setWfSteps((prev) => prev.filter((_, i) => i !== idx))}
                      disabled={wfSteps.length <= 1}
                    >
                      ×
                    </button>
                  </div>
                  <input
                    className="input"
                    value={st.paramsText}
                    onChange={(e) => setWfSteps((prev) => prev.map((x, i) => (i === idx ? { ...x, paramsText: e.target.value } : x)))}
                    placeholder='{"prompt": "step input"}'
                  />
                </div>
              ))}
              <div style={{ display: "flex", gap: 8 }}>
                <button
                  className="btn"
                  onClick={() =>
                    setWfSteps((prev) => [
                      ...prev,
                      { id: `step_${prev.length + 1}`, skill_id: "filmcraft-remotion", paramsText: "{}" },
                    ])
                  }
                >
                  <Plus size={12} /> Add Step
                </button>
                <button className="btn btn-primary" disabled={!wfName.trim()} onClick={handleSaveWorkflow}>
                  Save Workflow
                </button>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Subtab 2: AI Orchestrator */}
      {subtab === "orchestrator" && (
        <div className="card" style={{ marginBottom: 0 }}>
          <strong style={{ fontSize: 13, display: "flex", alignItems: "center", gap: 6, marginBottom: 8 }}>
            <Bot size={15} color="#38bdf8" /> Autonomous AI Instruction Orchestrator (Clarification &amp; Approval Gates)
          </strong>
          <textarea
            className="textarea"
            rows={3}
            value={orchPrompt}
            onChange={(e) => setOrchPrompt(e.target.value)}
            placeholder="Describe any complex task (e.g. 'Create a 30s SaaS UI demo with Unslop polish and check Remotion budget', or 'Publish latest clip to TikTok via Postiz')..."
          />
          <div style={{ display: "flex", gap: 8, marginTop: 8 }}>
            <button className="btn" disabled={orchBusy || !orchPrompt.trim()} onClick={() => handleRunOrchestrator(false)}>
              Plan &amp; Estimate Budget
            </button>
            <button className="btn btn-primary" disabled={orchBusy || !orchPrompt.trim()} onClick={() => handleRunOrchestrator(true)}>
              <Play size={12} /> {orchBusy ? "Orchestrating..." : "Execute Orchestration"}
            </button>
          </div>
          {orchResult && (
            <div style={{ marginTop: 12 }}>
              {orchResult.status === "awaiting_approval" && (
                <div className="card" style={{ borderColor: "#fbbf24", background: "rgba(251,191,36,0.08)" }}>
                  <div style={{ fontWeight: 600, fontSize: 12, color: "#fbbf24", display: "flex", alignItems: "center", gap: 6 }}>
                    <ShieldAlert size={14} /> Approval Required Before Execution
                  </div>
                  <div style={{ fontSize: 11.5, marginTop: 4 }}>{(orchResult.approval_reasons || []).join(" · ")}</div>
                  <div style={{ display: "flex", gap: 8, marginTop: 8 }}>
                    <button
                      className="btn btn-primary btn-icon"
                      onClick={async () => {
                        await resolveApproval(orchResult.approval_id, true);
                        await handleRunOrchestrator(true, orchResult.approval_id);
                      }}
                    >
                      Approve &amp; Execute
                    </button>
                    <button
                      className="btn btn-danger btn-icon"
                      onClick={async () => {
                        await resolveApproval(orchResult.approval_id, false);
                        await refreshOps();
                      }}
                    >
                      Reject
                    </button>
                  </div>
                </div>
              )}
              {orchResult.status === "needs_clarification" && (
                <div className="card" style={{ borderColor: "#38bdf8" }}>
                  <div style={{ fontWeight: 600, fontSize: 12 }}>Clarification Needed</div>
                  <ul style={{ margin: "6px 0 0 18px", fontSize: 11.5 }}>
                    {(orchResult.questions || []).map((q: string, idx: number) => (
                      <li key={idx}>{q}</li>
                    ))}
                  </ul>
                </div>
              )}
              <pre style={{ fontSize: 10.5, background: "var(--bg-void)", padding: 10, borderRadius: 8, overflowX: "auto", maxHeight: 340 }}>
                {JSON.stringify(orchResult, null, 2)}
              </pre>
            </div>
          )}
        </div>
      )}

      {/* Subtab 3: 212 Skills Registry + Schema & Enable Controls */}
      {subtab === "skills" && (
        <div style={{ display: "grid", gridTemplateColumns: "1.15fr 0.85fr", gap: 12, alignItems: "start" }}>
          <div className="card" style={{ marginBottom: 0 }}>
            <div style={{ display: "flex", gap: 8, marginBottom: 10 }}>
              <input
                className="input"
                placeholder={`Filter all ${skills.length} skills by ID, category, or capability...`}
                value={skillQuery}
                onChange={(e) => setSkillQuery(e.target.value)}
              />
            </div>
            <div style={{ maxHeight: 460, overflowY: "auto", display: "flex", flexDirection: "column", gap: 6 }}>
              {filteredSkills.slice(0, 120).map((s) => (
                <div
                  key={s.id}
                  style={{
                    display: "flex",
                    justifyContent: "space-between",
                    alignItems: "center",
                    gap: 8,
                    padding: "7px 9px",
                    borderRadius: 8,
                    background: selectedSkill?.id === s.id ? "var(--bg-elevated)" : "var(--bg-void)",
                    border: `1px solid ${selectedSkill?.id === s.id ? "var(--accent-cyan)" : "var(--border-subtle)"}`,
                  }}
                >
                  <button
                    type="button"
                    onClick={() => setSelectedSkill(s)}
                    style={{
                      flex: 1,
                      textAlign: "left",
                      background: "transparent",
                      border: "none",
                      color: "var(--text-main)",
                      cursor: "pointer",
                      padding: 0,
                    }}
                  >
                    <div style={{ fontSize: 12, fontWeight: 600 }}>
                      {s.id}{" "}
                      <span style={{ fontSize: 10, color: "var(--text-muted)", fontWeight: 400 }}>
                        [{s.category} · v{s.version || "1.0.0"}]
                      </span>
                    </div>
                    <div style={{ fontSize: 10.5, color: "var(--text-muted)" }}>{String(s.description || "").slice(0, 110)}</div>
                  </button>
                  <button
                    className={`btn btn-icon ${s.enabled !== false ? "btn-primary" : "btn-danger"}`}
                    onClick={async () => {
                      await toggleStudioSkill(s.id, s.enabled === false);
                      await refreshOps();
                    }}
                  >
                    {s.enabled !== false ? "Enabled" : "Disabled"}
                  </button>
                </div>
              ))}
            </div>
          </div>

          <div className="card" style={{ marginBottom: 0 }}>
            <strong style={{ fontSize: 13 }}>Skill Inspector &amp; Direct Execution</strong>
            {selectedSkill ? (
              <div style={{ marginTop: 8, display: "flex", flexDirection: "column", gap: 8 }}>
                <div style={{ fontWeight: 700, fontSize: 13, color: "var(--accent-cyan)" }}>{selectedSkill.name || selectedSkill.id}</div>
                <div style={{ fontSize: 11.5 }}>{selectedSkill.description}</div>
                <div style={{ fontSize: 10.5, color: "var(--text-muted)" }}>
                  Method: <strong>{selectedSkill.execution_method}</strong> · Safety: <strong>{selectedSkill.safety_status}</strong>
                </div>
                <div style={{ fontSize: 10.5, color: "var(--text-muted)" }}>
                  Dependencies: {(selectedSkill.dependencies || []).join(", ")}
                </div>
                <textarea
                  className="textarea"
                  rows={3}
                  value={skillParamsText}
                  onChange={(e) => setSkillParamsText(e.target.value)}
                  placeholder='{"prompt": "test"}'
                />
                <button className="btn btn-primary" onClick={() => handleExecuteSkill(selectedSkill.id)}>
                  <Play size={12} /> Run {selectedSkill.id}
                </button>
                {skillOutput && (
                  <pre style={{ fontSize: 10, background: "var(--bg-void)", padding: 8, borderRadius: 8, overflowX: "auto", maxHeight: 220 }}>
                    {JSON.stringify(skillOutput, null, 2)}
                  </pre>
                )}
              </div>
            ) : (
              <div style={{ fontSize: 11.5, color: "var(--text-muted)", marginTop: 8 }}>
                Click any skill on the left to inspect its JSON schemas, permissions, and safety status or run it cleanly.
              </div>
            )}
          </div>
        </div>
      )}

      {/* Subtab 4: Queue & Hardware Performance Monitor */}
      {subtab === "queue" && (
        <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
          <div className="ops-grid">
            <div className="card" style={{ marginBottom: 0 }}>
              <div style={{ fontSize: 11, color: "var(--text-muted)" }}>Hardware Profile</div>
              <div className="ops-stat-val">{hw.hardware_mode || "balanced"}</div>
              <div style={{ fontSize: 11, color: "var(--text-muted)" }}>
                {hw.gpu_name || "CPU"} · {hw.preferred_video_encoder || "libx264"} · {hw.cpu_cores_logical || 0} Threads
              </div>
            </div>
            <div className="card" style={{ marginBottom: 0 }}>
              <div style={{ fontSize: 11, color: "var(--text-muted)" }}>Memory &amp; VRAM</div>
              <div className="ops-stat-val">{hw.ram_free_gb || 0} / {hw.ram_total_gb || 0} GB</div>
              <div style={{ fontSize: 11, color: "var(--text-muted)" }}>VRAM: {hw.vram_total_mb || 0} MB · LowMem: {String(hw.low_memory_mode)}</div>
            </div>
            <div className="card" style={{ marginBottom: 0 }}>
              <div style={{ fontSize: 11, color: "var(--text-muted)" }}>SQLite Catalog</div>
              <div className="ops-stat-val">{counts.projects || 0} Projects · {counts.skills_enabled || 0}/{counts.skills_total || 212} Skills</div>
              <div style={{ fontSize: 11, color: "var(--text-muted)" }}>{counts.workflows || 0} Workflows · {counts.outputs || 0} Rendered Outputs</div>
            </div>
          </div>

          <div className="card" style={{ marginBottom: 0 }}>
            <strong style={{ fontSize: 13, display: "flex", alignItems: "center", gap: 6, marginBottom: 8 }}>
              <Activity size={14} color="#4cc38a" /> Background Job Worker Queue ({jobs.length})
            </strong>
            {jobs.length === 0 ? (
              <div style={{ fontSize: 11.5, color: "var(--text-muted)" }}>No background jobs recorded yet.</div>
            ) : (
              <div style={{ display: "flex", flexDirection: "column", gap: 6 }}>
                {jobs.map((j) => (
                  <div key={j.job_id} style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 10, padding: 8, borderRadius: 8, background: "var(--bg-void)", border: "1px solid var(--border-subtle)" }}>
                    <div style={{ flex: 1 }}>
                      <div style={{ fontSize: 12, fontWeight: 600 }}>
                        {j.job_id} <span style={{ color: "var(--accent-cyan)" }}>[{j.job_type || "render"} · {j.status}]</span>
                      </div>
                      <div style={{ fontSize: 11, color: "var(--text-muted)" }}>{j.message || j.error || "Ready"} ({j.progress || 0}%)</div>
                    </div>
                    <div style={{ display: "flex", gap: 6 }}>
                      {["queued", "running"].includes(j.status) && (
                        <button className="btn btn-danger btn-icon" onClick={async () => { await cancelJob(j.job_id); await refreshOps(); }}>
                          <Square size={11} /> Cancel
                        </button>
                      )}
                      {j.status === "failed" && j.job_type === "render" && (
                        <button className="btn btn-icon" onClick={async () => { const r = await retryJob(j.job_id); onMonitorJob(r.job_id, "Retried job"); await refreshOps(); }}>
                          <RotateCcw size={11} /> Retry
                        </button>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      )}

      {/* Subtab 5: Execution Logs & Production Memory */}
      {subtab === "history" && (
        <div style={{ display: "grid", gridTemplateColumns: "1.2fr 0.8fr", gap: 12, alignItems: "start" }}>
          <div className="card" style={{ marginBottom: 0 }}>
            <strong style={{ fontSize: 13 }}>Structured SQLite Execution Audit Log ({logs.length})</strong>
            <div style={{ maxHeight: 420, overflowY: "auto", marginTop: 8, display: "flex", flexDirection: "column", gap: 5 }}>
              {logs.map((lg) => (
                <div key={lg.id} style={{ padding: "6px 8px", borderRadius: 7, background: "var(--bg-void)", border: "1px solid var(--border-subtle)", fontSize: 11 }}>
                  <div style={{ display: "flex", justifyContent: "space-between", fontWeight: 600 }}>
                    <span>{lg.entity_type}:{lg.entity_id} ({lg.action})</span>
                    <span style={{ color: lg.status === "failed" ? "#ef4444" : "#4cc38a" }}>{lg.status} · {Math.round(lg.duration_ms || 0)}ms</span>
                  </div>
                  {lg.error && <div style={{ color: "#ef4444", fontSize: 10.5 }}>{lg.error}</div>}
                </div>
              ))}
            </div>
          </div>
          <div className="card" style={{ marginBottom: 0 }}>
            <strong style={{ fontSize: 13 }}>Production Memory &amp; Learned Preferences</strong>
            <pre style={{ fontSize: 10.5, background: "var(--bg-void)", padding: 10, borderRadius: 8, overflowX: "auto", maxHeight: 420, marginTop: 8 }}>
              {JSON.stringify(memory || {}, null, 2)}
            </pre>
          </div>
        </div>
      )}

      {/* Subtab 6: Settings, DPAPI Secrets, Theme & Approvals */}
      {subtab === "settings" && (
        <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 12, alignItems: "start" }}>
          <div className="card" style={{ marginBottom: 0, display: "flex", flexDirection: "column", gap: 10 }}>
            <strong style={{ fontSize: 13, display: "flex", alignItems: "center", gap: 6 }}>
              <KeyRound size={14} color="#38bdf8" /> Appearance, Secrets (Windows DPAPI) &amp; Config
            </strong>
            <div style={{ display: "flex", gap: 8, alignItems: "center" }}>
              <span style={{ fontSize: 12 }}>Studio Theme:</span>
              <button className={`btn btn-icon ${theme === "dark" ? "btn-primary" : ""}`} onClick={() => onChangeTheme("dark")}>Dark</button>
              <button className={`btn btn-icon ${theme === "light" ? "btn-primary" : ""}`} onClick={() => onChangeTheme("light")}>Light</button>
            </div>
            <div style={{ borderTop: "1px solid var(--border-subtle)", paddingTop: 8 }}>
              <div style={{ fontSize: 11, fontWeight: 600, marginBottom: 6 }}>Postiz Social Bridge (DPAPI Encrypted API Key)</div>
              <div style={{ display: "flex", flexDirection: "column", gap: 6 }}>
                <input className="input" value={postizUrl} onChange={(e) => setPostizUrl(e.target.value)} placeholder="https://api.postiz.com" />
                <input className="input" type="password" value={postizKey} onChange={(e) => setPostizKey(e.target.value)} placeholder="Enter Postiz API key..." />
                <button
                  className="btn btn-primary"
                  onClick={async () => {
                    await savePostizConfig(postizUrl, postizKey);
                    setPostizKey("");
                    await refreshOps();
                    onStatusMsg("Saved Postiz configuration via Windows DPAPI encryption.");
                  }}
                >
                  Save Postiz Credentials
                </button>
              </div>
            </div>
            <div style={{ borderTop: "1px solid var(--border-subtle)", paddingTop: 8 }}>
              <div style={{ fontSize: 11, fontWeight: 600, marginBottom: 6 }}>Custom Workspace Preference</div>
              <div style={{ display: "flex", gap: 6, marginBottom: 6 }}>
                <input className="input" value={prefKey} onChange={(e) => setPrefKey(e.target.value)} placeholder="Preference key" />
                <input className="input" type={prefSecret ? "password" : "text"} value={prefVal} onChange={(e) => setPrefVal(e.target.value)} placeholder="Value" />
              </div>
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                <label style={{ fontSize: 11, display: "flex", alignItems: "center", gap: 5 }}>
                  <input type="checkbox" checked={prefSecret} onChange={(e) => setPrefSecret(e.target.checked)} /> Encrypt as secret
                </label>
                <button
                  className="btn btn-icon"
                  disabled={!prefKey.trim()}
                  onClick={async () => {
                    await saveSetting(prefKey.trim(), prefVal, prefSecret);
                    setPrefKey("");
                    setPrefVal("");
                    await refreshOps();
                  }}
                >
                  Save Preference
                </button>
              </div>
              <pre style={{ fontSize: 10, background: "var(--bg-void)", padding: 8, borderRadius: 7, marginTop: 8, maxHeight: 160, overflow: "auto" }}>
                {JSON.stringify(prefs, null, 2)}
              </pre>
            </div>
          </div>

          <div className="card" style={{ marginBottom: 0 }}>
            <strong style={{ fontSize: 13, display: "flex", alignItems: "center", gap: 6, marginBottom: 8 }}>
              <ShieldAlert size={14} color="#fbbf24" /> Operator Approval Queue ({approvals.length})
            </strong>
            {approvals.length === 0 ? (
              <div style={{ fontSize: 11.5, color: "var(--text-muted)" }}>No pending or recent approval requests.</div>
            ) : (
              <div style={{ display: "flex", flexDirection: "column", gap: 6 }}>
                {approvals.map((a) => (
                  <div key={a.approval_id} className="card" style={{ marginBottom: 0, background: "var(--bg-void)" }}>
                    <div style={{ display: "flex", justifyContent: "space-between", fontSize: 11.5, fontWeight: 600 }}>
                      <span>{a.action} ({a.risk_level})</span>
                      <span style={{ color: a.status === "approved" ? "#4cc38a" : a.status === "rejected" ? "#ef4444" : "#fbbf24" }}>
                        {a.status.toUpperCase()}
                      </span>
                    </div>
                    <div style={{ fontSize: 11, color: "var(--text-muted)", margin: "4px 0" }}>{a.description}</div>
                    {a.status === "pending" && (
                      <div style={{ display: "flex", gap: 6 }}>
                        <button className="btn btn-primary btn-icon" onClick={async () => { await resolveApproval(a.approval_id, true); await refreshOps(); }}>
                          <CheckCircle2 size={11} /> Approve
                        </button>
                        <button className="btn btn-danger btn-icon" onClick={async () => { await resolveApproval(a.approval_id, false); await refreshOps(); }}>
                          <XCircle size={11} /> Reject
                        </button>
                      </div>
                    )}
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
};
