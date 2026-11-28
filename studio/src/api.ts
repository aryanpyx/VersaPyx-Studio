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

export async function fetchHealth(): Promise<{ status: string; hardware: HardwareInfo }> {
  const res = await fetch("/api/health");
  return res.json();
}

export async function fetchPresets(): Promise<{
  editing_presets: EditingPreset[];
  style_profiles_30?: any[];
  color_presets: ColorPreset[];
}> {
  const res = await fetch("/api/presets");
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
