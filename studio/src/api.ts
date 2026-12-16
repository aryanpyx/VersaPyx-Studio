export interface HardwareInfo {
  os_name: string;
  cpu_cores_logical: number;
  ram_total_gb: number;
  ram_free_gb: number;
  gpu_name: string | null;
  vram_total_mb: number;
  cuda_available: boolean;
  nvenc_h264: boolean;
  blender_path: string | null;
  effectcraft_path: string | null;
  filmcraft_bin_path: string | null;
  preferred_video_encoder: string;
  low_memory_mode: boolean;
}

export interface MediaAsset {
  asset_id: string;
  path: string;
  filename: string;
  kind: string;
  width: number;
  height: number;
  orientation: string;
  duration_sec: number;
  sharpness_score: number;
  is_blurry: boolean;
  exposure_status: string;
  camera_motion: string;
  duplicate_of: string | null;
  quality_score: number;
  preview_url?: string | null;
  notes: string[];
}

export interface EditingPreset {
  id: string;
  name: string;
  category: string;
  description: string;
  defaultAspectRatio: "16:9" | "9:16" | "1:1";
  defaultFps: 24 | 30 | 60;
  targetDurationSec: number;
  palette: Record<string, string>;
  typography: Record<string, unknown>;
  colorGrading: { presetId: string };
}

export interface ColorPreset {
  id: string;
  name: string;
}

async function apiFetch<T = any>(url: string, init?: RequestInit): Promise<T> {
  const res = await fetch(url, init);
  if (!res.ok) {
    let detail = "";
    try {
      const txt = await res.text();
      try {
        const j = JSON.parse(txt);
        detail = j.detail || txt;
      } catch {
        detail = txt;
      }
    } catch {
      detail = `HTTP ${res.status}`;
    }
    throw new Error(detail || `HTTP ${res.status}`);
  }
  return res.json() as Promise<T>;
}

export async function fetchHealth(): Promise<{ status: string; hardware: HardwareInfo }> {
  return apiFetch("/api/health");
}

export async function fetchPresets(): Promise<{
  editing_presets: EditingPreset[];
  style_profiles_30?: any[];
  color_presets: ColorPreset[];
}> {
  return apiFetch("/api/presets");
}

export async function fetchSkills() {
  return apiFetch("/api/skills");
}

export async function toggleStudioSkill(skillId: string, enabled: boolean) {
  return apiFetch(`/api/skills/${encodeURIComponent(skillId)}/toggle`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ enabled }),
  });
}

export async function runStudioSkill(skillId: string, params: Record<string, unknown> = {}) {
  return apiFetch(`/api/skills/${encodeURIComponent(skillId)}/run`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(params),
  });
}

export async function fetchAntigravityStatus() {
  const res = await fetch("/api/antigravity/status");
  return res.json();
}

export async function testAntigravityMcp() {
  const res = await fetch("/api/antigravity/test-mcp", { method: "POST" });
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

export async function fetchSystemCapabilities() {
  const res = await fetch("/api/system/capabilities");
  return res.json();
}

export async function searchSemanticMedia(query: string) {
  const res = await fetch(`/api/search?q=${encodeURIComponent(query)}`);
  return res.json();
}

export async function fetchVoicePresets() {
  const res = await fetch("/api/voice/presets");
  return res.json();
}

export async function synthesizeVoice(script: string, preset: string, language: string) {
  const res = await fetch("/api/voice/synthesize", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ script, preset, language }),
  });
  return res.json();
}

export async function fetchSixPassReview(projectId: string) {
  const res = await fetch(`/api/projects/${projectId}/review`);
  return res.json();
}

export async function repurposeMedia(inputPath: string, targetFormat: string) {
  const res = await fetch(`/api/repurpose?input_path=${encodeURIComponent(inputPath)}&target_format=${encodeURIComponent(targetFormat)}`, {
    method: "POST",
  });
  return res.json();
}

export async function restoreVideo(input_path: string, upscale_to_1080p = false, deinterlace = false) {
  const res = await fetch("/api/restore", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ input_path, upscale_to_1080p, deinterlace }),
  });
  return res.json();
}

export async function fetchMedia(): Promise<{ assets: MediaAsset[]; count: number }> {
  const res = await fetch("/api/media");
  return res.json();
}

export async function uploadFiles(files: FileList | File[], category = "auto"): Promise<{ uploaded: MediaAsset[] }> {
  const form = new FormData();
  Array.from(files).forEach((f) => form.append("files", f));
  form.append("category", category);
  const res = await fetch("/api/upload", { method: "POST", body: form });
  return res.json();
}

export async function previewPlan(payload: Record<string, unknown>) {
  const res = await fetch("/api/plan", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  return res.json();
}

export async function searchOpenverse(query: string) {
  const res = await fetch(`/api/openverse/audio?q=${encodeURIComponent(query)}`);
  return res.json();
}

export async function startRenderJob(payload: Record<string, unknown>): Promise<{ job_id: string }> {
  const res = await fetch("/api/render", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  return res.json();
}

export async function fetchJob(jobId: string) {
  const res = await fetch(`/api/jobs/${jobId}`);
  return res.json();
}

export async function cancelJob(jobId: string) {
  const res = await fetch(`/api/jobs/${jobId}/cancel`, { method: "POST" });
  return res.json();
}

export async function retryJob(jobId: string) {
  const res = await fetch(`/api/jobs/${jobId}/retry`, { method: "POST" });
  return res.json();
}

export async function fetchProjects() {
  const res = await fetch("/api/projects");
  return res.json();
}

export async function fetchProjectTimeline(projectId: string) {
  const res = await fetch(`/api/projects/${projectId}/timeline`);
  return res.json();
}

export async function openInDesktop(projectId: string) {
  const res = await fetch(`/api/projects/${projectId}/open-desktop`, { method: "POST" });
  return res.json();
}

// ── Active Studio State, Antigravity Bridge & NLE Timeline Editing APIs ───────

export async function fetchStudioActive() {
  const res = await fetch("/api/studio/active");
  return res.json();
}

export async function importVideoToTimeline(video_path: string, auto_split_scenes = true, preset_id = "clean-commercial", project_id?: string) {
  const res = await fetch("/api/timeline/import", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ video_path, auto_split_scenes, preset_id, project_id }),
  });
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

export async function splitTimelineClip(projectId: string, clip_id: string, at_sec: number) {
  const res = await fetch(`/api/timeline/${projectId}/split`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ clip_id, at_sec }),
  });
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

export async function trimTimelineClip(
  projectId: string,
  payload: { clip_id: string; start_sec?: number; duration_sec?: number; source_in_sec?: number; speed?: number; track?: string }
) {
  const res = await fetch(`/api/timeline/${projectId}/trim`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  return res.json();
}

export async function addTimelineClip(
  projectId: string,
  payload: { asset_path?: string | null; track?: string; start_sec?: number; duration_sec?: number; asset_kind?: string; overlay?: Record<string, unknown> }
) {
  const res = await fetch(`/api/timeline/${projectId}/clip/add`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  return res.json();
}

export async function updateTimelineClip(projectId: string, clipId: string, patch: Record<string, unknown>) {
  const res = await fetch(`/api/timeline/${projectId}/clip/${clipId}`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(patch),
  });
  return res.json();
}

export async function updateTimelineGlobal(projectId: string, patch: Record<string, unknown>) {
  const res = await fetch(`/api/timeline/${projectId}/global`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(patch),
  });
  return res.json();
}

export async function deleteTimelineClip(projectId: string, clipId: string, ripple = false) {
  const res = await fetch(`/api/timeline/${projectId}/clip/${clipId}?ripple=${ripple}`, { method: "DELETE" });
  return res.json();
}

export async function undoTimeline(projectId: string) {
  const res = await fetch(`/api/timeline/${projectId}/undo`, { method: "POST" });
  return res.json();
}

export async function redoTimeline(projectId: string) {
  const res = await fetch(`/api/timeline/${projectId}/redo`, { method: "POST" });
  return res.json();
}

export async function copilotTimelineEdit(projectId: string, instruction: string, playhead_sec = 0, selected_clip_id?: string | null) {
  const res = await fetch(`/api/timeline/${projectId}/copilot`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ instruction, playhead_sec, selected_clip_id }),
  });
  return res.json();
}

export async function renderEditedTimeline(
  projectId: string,
  payload: { export_format: string; resolution?: string; fps?: number; use_remotion?: boolean; generate_fcproj?: boolean }
): Promise<{ job_id: string }> {
  const res = await fetch(`/api/timeline/${projectId}/render`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  return res.json();
}

export async function startYoutubeClipJob(url: string, count = 5, min_sec = 20, max_sec = 40): Promise<{ job_id: string }> {
  const res = await fetch("/api/clipper/youtube", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ url, count, min_sec, max_sec }),
  });
  return res.json();
}

export async function fetchGeneratedShorts() {
  const res = await fetch("/api/clipper/shorts");
  return res.json();
}

// ── yt-dlp, AutoClip, and Postiz Integration APIs ─────────────────────────────

export async function fetchYtdlpStatus() {
  const res = await fetch("/api/ytdlp/status");
  return res.json();
}

export async function probeYtdlpUrl(url: string) {
  const res = await fetch("/api/ytdlp/probe-url", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ url }),
  });
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

export async function downloadYtdlpMedia(payload: {
  url: string;
  audio_only?: boolean;
  write_subtitles?: boolean;
  max_height?: number;
  async_job?: boolean;
}) {
  const res = await fetch("/api/ytdlp/download", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

export async function fetchAutoclipStatus() {
  const res = await fetch("/api/autoclip/status");
  return res.json();
}

export async function renderAutoclipProduce(payload: {
  source: string;
  platforms: string[];
  template?: string;
  clip_count?: number;
  subtitles?: boolean;
  export_kits?: boolean;
  transcribe?: boolean;
}) {
  const res = await fetch("/api/autoclip/render", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

export async function fetchPostizStatus(checkLive = false) {
  const res = await fetch(`/api/postiz/status?check_live=${checkLive ? "true" : "false"}`);
  return res.json();
}

export async function savePostizConfig(base_url: string, api_key: string) {
  const res = await fetch("/api/postiz/config", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ base_url, api_key }),
  });
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

export async function fetchPostizIntegrations() {
  const res = await fetch("/api/postiz/integrations");
  return res.json();
}

export async function fetchPostizPosts() {
  const res = await fetch("/api/postiz/posts");
  return res.json();
}

export async function importFramecapSrt(project_id: string, srt_text: string) {
  const res = await fetch("/api/framecap/import-srt", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ project_id, srt_text }),
  });
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

export async function publishPostizPost(payload: {
  content: string;
  media_paths?: string[];
  integration_ids?: string[];
  provider_types?: string[];
  publish_type?: "draft" | "schedule" | "now";
  scheduled_at?: string;
  title?: string;
  tags?: string[];
}) {
  return apiFetch("/api/postiz/publish", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
}

// ── Studio Ops, Workflows, AI Orchestrator, Jobs, Logs, Settings, Approvals ───

export async function fetchJobs(limit = 50) {
  return apiFetch(`/api/jobs?limit=${limit}`);
}

export async function fetchWorkflows() {
  return apiFetch("/api/workflows");
}

export async function saveWorkflow(payload: {
  workflow_id?: string;
  name: string;
  description?: string;
  steps: Array<{ id: string; skill_id: string; mode?: string; depends_on?: string[]; params?: Record<string, unknown> }>;
}) {
  return apiFetch("/api/workflows", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
}

export async function deleteWorkflow(workflowId: string) {
  return apiFetch(`/api/workflows/${encodeURIComponent(workflowId)}`, { method: "DELETE" });
}

export async function runWorkflow(workflowId: string, payload: { inputs?: Record<string, unknown>; project_id?: string; async_job?: boolean } = {}) {
  return apiFetch(`/api/workflows/${encodeURIComponent(workflowId)}/run`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
}

export async function orchestrateInstruction(payload: {
  instruction: string;
  project_id?: string | null;
  inputs?: Record<string, unknown>;
  approval_id?: string;
  execute?: boolean;
}) {
  return apiFetch("/api/orchestrate", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
}

export async function fetchExecutionLogs(limit = 100, entityType?: string) {
  const qs = entityType ? `?limit=${limit}&entity_type=${encodeURIComponent(entityType)}` : `?limit=${limit}`;
  return apiFetch(`/api/logs${qs}`);
}

export async function fetchMetrics() {
  return apiFetch("/api/metrics");
}

export async function fetchMemorySummary() {
  return apiFetch("/api/memory");
}

export async function fetchSettings() {
  return apiFetch("/api/settings");
}

export async function saveSetting(key: string, value: unknown, is_secret = false) {
  return apiFetch("/api/settings", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ key, value, is_secret }),
  });
}

export async function fetchApprovals(status?: string) {
  return apiFetch(status ? `/api/approvals?status=${encodeURIComponent(status)}` : "/api/approvals");
}

export async function resolveApproval(approvalId: string, approved: boolean) {
  return apiFetch(`/api/approvals/${encodeURIComponent(approvalId)}/resolve`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ approved }),
  });
}
