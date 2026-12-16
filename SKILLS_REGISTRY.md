# VersaPyx Studio — Unified Skills Registry (`SKILLS_REGISTRY.md`)

Auto-verified from `SKILL_REGISTRY.json` (`total_skills`: **212**, SQLite `skills` table synchronized on startup).

## Category Breakdown

| Category | Count | Primary Execution Method | Safety Audit |
|---|---:|---|---|
| CORE | 14 | `blender_headless, node_remotion_renderer, python_orchestrator` | 14/14 verified |
| Creative Direction and Storytelling | 10 | `python_orchestrator` | 10/10 verified |
| Raw Footage Intelligence | 10 | `python_orchestrator` | 10/10 verified |
| Professional Video Editing | 10 | `python_ffmpeg` | 10/10 verified |
| Long-Form and Documentary Editing | 10 | `python_ffmpeg` | 10/10 verified |
| Advanced Motion Graphics | 10 | `node_remotion_renderer` | 10/10 verified |
| Cinematic Camera and Movement | 10 | `python_orchestrator` | 10/10 verified |
| VFX and Compositing | 10 | `blender_or_webgl` | 10/10 verified |
| Professional Colour Grading | 10 | `python_ffmpeg_lut` | 10/10 verified |
| Image and Video Restoration | 10 | `python_orchestrator` | 10/10 verified |
| Audio Engineering and Sound Design | 10 | `python_audio_engine` | 10/10 verified |
| AI Voice Generation and Dubbing | 10 | `python_audio_engine` | 10/10 verified |
| Music and Audio Synchronization | 10 | `python_audio_engine` | 10/10 verified |
| Captions, Graphics and Accessibility | 10 | `python_whisperx` | 10/10 verified |
| Rendering and Infrastructure | 10 | `python_orchestrator` | 10/10 verified |
| Automation and Quality Assurance | 10 | `python_orchestrator` | 10/10 verified |
| EXTERNAL-UPSTREAM | 48 | `adapter_bridge, blender_headless, local_web_studio` | 48/48 verified |

## Metadata Schema & Enablement Controls

- Every skill record stores `id`, `name`, `description`, `category`, `version`, `origin`, `skill_path`, `entrypoint`, `execution_method`, `dependencies`, `required_permissions`, `resource_requirements`, `input_schema`, `output_schema`, `config_options`, `safety_status`, and `enabled` (`engine/orchestration/skill_metadata.py`, `engine/db/database.py`).
- Skill documentation (`SKILL.md`) is treated as untrusted input via `audit_skill_markdown()` (`engine/security.py`), scanning frontmatter and flagging unsafe shell directives without executing markdown.
- Any skill can be toggled at runtime via `POST /api/skills/{skill_id}/toggle`; disabled skills return HTTP `403` when invoked directly or inside workflows.

## Complete Skill Catalog (212 Entries)

| Skill ID | Category | Method | Dependencies | Permissions | Version | Safety |
|---|---|---|---|---|---|---|
| `filmcraft-master-director` | CORE | `python_orchestrator` | `ffmpeg, ffprobe, opencv-python, fastapi` | `filesystem.read, filesystem.write, process.ffmpeg` | 1.0.0 | verified |
| `filmcraft-media-analysis` | CORE | `python_orchestrator` | `ffmpeg, ffprobe, opencv-python, fastapi` | `filesystem.read, filesystem.write, process.ffmpeg` | 1.0.0 | verified |
| `filmcraft-video-editor` | CORE | `python_orchestrator` | `ffmpeg, ffprobe, opencv-python, fastapi` | `filesystem.read, filesystem.write, process.ffmpeg` | 1.0.0 | verified |
| `filmcraft-motion-design` | CORE | `python_orchestrator` | `ffmpeg, ffprobe, opencv-python, fastapi` | `filesystem.read, filesystem.write, process.ffmpeg` | 1.0.0 | verified |
| `filmcraft-cinematic-vfx` | CORE | `python_orchestrator` | `ffmpeg, ffprobe, opencv-python, fastapi` | `filesystem.read, filesystem.write, process.ffmpeg` | 1.0.0 | verified |
| `filmcraft-color-grading` | CORE | `python_orchestrator` | `ffmpeg, ffprobe, opencv-python, fastapi` | `filesystem.read, filesystem.write, process.ffmpeg` | 1.0.0 | verified |
| `filmcraft-audio-engine` | CORE | `python_orchestrator` | `ffmpeg, ffprobe, opencv-python, fastapi` | `filesystem.read, filesystem.write, process.ffmpeg` | 1.0.0 | verified |
| `filmcraft-caption-engine` | CORE | `python_orchestrator` | `ffmpeg, ffprobe, opencv-python, fastapi` | `filesystem.read, filesystem.write, process.ffmpeg` | 1.0.0 | verified |
| `filmcraft-storyboard` | CORE | `python_orchestrator` | `ffmpeg, ffprobe, opencv-python, fastapi` | `filesystem.read, filesystem.write, process.ffmpeg` | 1.0.0 | verified |
| `filmcraft-remotion` | CORE | `node_remotion_renderer` | `node, remotion, chromium` | `filesystem.read, filesystem.write, process.node` | 4.0.4 | verified |
| `filmcraft-blender` | CORE | `blender_headless` | `blender-5.3.0, ffmpeg` | `filesystem.read, filesystem.write, process.blender` | 5.3.0 | verified |
| `filmcraft-ffmpeg` | CORE | `python_orchestrator` | `ffmpeg, ffprobe, opencv-python, fastapi` | `filesystem.read, filesystem.write, process.ffmpeg` | 1.0.0 | verified |
| `filmcraft-quality-assurance` | CORE | `python_orchestrator` | `ffmpeg, ffprobe, opencv-python, fastapi` | `filesystem.read, filesystem.write, process.ffmpeg` | 1.0.0 | verified |
| `filmcraft-final-export` | CORE | `python_orchestrator` | `ffmpeg, ffprobe, opencv-python, fastapi` | `filesystem.read, filesystem.write, process.ffmpeg` | 1.0.0 | verified |
| `filmcraft-creative-brief-analysis` | Creative Direction and Storytelling | `python_orchestrator` | `ffmpeg, ffprobe, opencv-python, fastapi` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-audience-analysis` | Creative Direction and Storytelling | `python_orchestrator` | `ffmpeg, ffprobe, opencv-python, fastapi` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-narrative-architecture` | Creative Direction and Storytelling | `python_orchestrator` | `ffmpeg, ffprobe, opencv-python, fastapi` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-emotional-arc` | Creative Direction and Storytelling | `python_orchestrator` | `ffmpeg, ffprobe, opencv-python, fastapi` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-storyboard-generation` | Creative Direction and Storytelling | `python_orchestrator` | `ffmpeg, ffprobe, opencv-python, fastapi` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-shot-list-planning` | Creative Direction and Storytelling | `python_orchestrator` | `ffmpeg, ffprobe, opencv-python, fastapi` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-visual-language` | Creative Direction and Storytelling | `python_orchestrator` | `ffmpeg, ffprobe, opencv-python, fastapi` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-reference-style-analysis` | Creative Direction and Storytelling | `python_orchestrator` | `ffmpeg, ffprobe, opencv-python, fastapi` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-hook-engineering` | Creative Direction and Storytelling | `python_orchestrator` | `ffmpeg, ffprobe, opencv-python, fastapi` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-retention-editing` | Creative Direction and Storytelling | `python_orchestrator` | `ffmpeg, ffprobe, opencv-python, fastapi` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-media-ingestion` | Raw Footage Intelligence | `python_orchestrator` | `ffmpeg, ffprobe, opencv-python, fastapi` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-metadata-extraction` | Raw Footage Intelligence | `python_orchestrator` | `ffmpeg, ffprobe, opencv-python, fastapi` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-automatic-shot-detection` | Raw Footage Intelligence | `python_orchestrator` | `ffmpeg, ffprobe, opencv-python, fastapi` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-semantic-video-search` | Raw Footage Intelligence | `python_orchestrator` | `ffmpeg, ffprobe, opencv-python, fastapi` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-object-detection` | Raw Footage Intelligence | `python_orchestrator` | `ffmpeg, ffprobe, opencv-python, fastapi` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-subject-tracking` | Raw Footage Intelligence | `python_orchestrator` | `ffmpeg, ffprobe, opencv-python, fastapi` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-duplicate-detection` | Raw Footage Intelligence | `python_orchestrator` | `ffmpeg, ffprobe, opencv-python, fastapi` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-blur-detection` | Raw Footage Intelligence | `python_orchestrator` | `ffmpeg, ffprobe, opencv-python, fastapi` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-camera-shake-analysis` | Raw Footage Intelligence | `python_orchestrator` | `ffmpeg, ffprobe, opencv-python, fastapi` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-footage-quality-ranking` | Raw Footage Intelligence | `python_orchestrator` | `ffmpeg, ffprobe, opencv-python, fastapi` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-intelligent-rough-cut` | Professional Video Editing | `python_ffmpeg` | `ffmpeg, ffprobe, opencv-python` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-fine-cut-editor` | Professional Video Editing | `python_ffmpeg` | `ffmpeg, ffprobe, opencv-python` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-frame-accurate-trimming` | Professional Video Editing | `python_ffmpeg` | `ffmpeg, ffprobe, opencv-python` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-match-cut` | Professional Video Editing | `python_ffmpeg` | `ffmpeg, ffprobe, opencv-python` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-j-cut` | Professional Video Editing | `python_ffmpeg` | `ffmpeg, ffprobe, opencv-python` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-l-cut` | Professional Video Editing | `python_ffmpeg` | `ffmpeg, ffprobe, opencv-python` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-multicam-editor` | Professional Video Editing | `python_ffmpeg` | `ffmpeg, ffprobe, opencv-python` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-continuity-editor` | Professional Video Editing | `python_ffmpeg` | `ffmpeg, ffprobe, opencv-python` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-broll-placement` | Professional Video Editing | `python_ffmpeg` | `ffmpeg, ffprobe, opencv-python` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-montage-editor` | Professional Video Editing | `python_ffmpeg` | `ffmpeg, ffprobe, opencv-python` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-long-form-director` | Long-Form and Documentary Editing | `python_ffmpeg` | `ffmpeg, ffprobe, opencv-python` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-chapter-generation` | Long-Form and Documentary Editing | `python_ffmpeg` | `ffmpeg, ffprobe, opencv-python` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-documentary-storytelling` | Long-Form and Documentary Editing | `python_ffmpeg` | `ffmpeg, ffprobe, opencv-python` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-interview-assembly` | Long-Form and Documentary Editing | `python_ffmpeg` | `ffmpeg, ffprobe, opencv-python` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-transcript-based-editing` | Long-Form and Documentary Editing | `python_ffmpeg` | `ffmpeg, ffprobe, opencv-python` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-topic-segmentation` | Long-Form and Documentary Editing | `python_ffmpeg` | `ffmpeg, ffprobe, opencv-python` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-context-memory` | Long-Form and Documentary Editing | `python_ffmpeg` | `ffmpeg, ffprobe, opencv-python` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-narrative-consistency` | Long-Form and Documentary Editing | `python_ffmpeg` | `ffmpeg, ffprobe, opencv-python` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-long-form-pacing` | Long-Form and Documentary Editing | `python_ffmpeg` | `ffmpeg, ffprobe, opencv-python` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-episode-assembly` | Long-Form and Documentary Editing | `python_ffmpeg` | `ffmpeg, ffprobe, opencv-python` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-kinetic-typography` | Advanced Motion Graphics | `node_remotion_renderer` | `node, remotion, gsap` | `filesystem.read, filesystem.write, process.node` | 2.0.0 | verified |
| `filmcraft-animated-title-sequences` | Advanced Motion Graphics | `node_remotion_renderer` | `node, remotion, gsap` | `filesystem.read, filesystem.write, process.node` | 2.0.0 | verified |
| `filmcraft-lower-third-design` | Advanced Motion Graphics | `node_remotion_renderer` | `node, remotion, gsap` | `filesystem.read, filesystem.write, process.node` | 2.0.0 | verified |
| `filmcraft-logo-animation` | Advanced Motion Graphics | `node_remotion_renderer` | `node, remotion, gsap` | `filesystem.read, filesystem.write, process.node` | 2.0.0 | verified |
| `filmcraft-shape-morphing` | Advanced Motion Graphics | `node_remotion_renderer` | `node, remotion, gsap` | `filesystem.read, filesystem.write, process.node` | 2.0.0 | verified |
| `filmcraft-path-animation` | Advanced Motion Graphics | `node_remotion_renderer` | `node, remotion, gsap` | `filesystem.read, filesystem.write, process.node` | 2.0.0 | verified |
| `filmcraft-parallax-animation` | Advanced Motion Graphics | `node_remotion_renderer` | `node, remotion, gsap` | `filesystem.read, filesystem.write, process.node` | 2.0.0 | verified |
| `filmcraft-data-visualization-motion` | Advanced Motion Graphics | `node_remotion_renderer` | `node, remotion, gsap` | `filesystem.read, filesystem.write, process.node` | 2.0.0 | verified |
| `filmcraft-editorial-motion-design` | Advanced Motion Graphics | `node_remotion_renderer` | `node, remotion, gsap` | `filesystem.read, filesystem.write, process.node` | 2.0.0 | verified |
| `filmcraft-ui-animation` | Advanced Motion Graphics | `node_remotion_renderer` | `node, remotion, gsap` | `filesystem.read, filesystem.write, process.node` | 2.0.0 | verified |
| `filmcraft-virtual-camera` | Cinematic Camera and Movement | `python_orchestrator` | `ffmpeg, ffprobe, opencv-python, fastapi` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-camera-dolly` | Cinematic Camera and Movement | `python_orchestrator` | `ffmpeg, ffprobe, opencv-python, fastapi` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-orbit-camera` | Cinematic Camera and Movement | `python_orchestrator` | `ffmpeg, ffprobe, opencv-python, fastapi` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-cinematic-zoom` | Cinematic Camera and Movement | `python_orchestrator` | `ffmpeg, ffprobe, opencv-python, fastapi` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-velocity-editing` | Cinematic Camera and Movement | `python_orchestrator` | `ffmpeg, ffprobe, opencv-python, fastapi` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-speed-ramping` | Cinematic Camera and Movement | `python_orchestrator` | `ffmpeg, ffprobe, opencv-python, fastapi` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-optical-flow` | Cinematic Camera and Movement | `python_orchestrator` | `ffmpeg, ffprobe, opencv-python, fastapi` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-frame-interpolation` | Cinematic Camera and Movement | `python_orchestrator` | `ffmpeg, ffprobe, opencv-python, fastapi` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-motion-blur` | Cinematic Camera and Movement | `python_orchestrator` | `ffmpeg, ffprobe, opencv-python, fastapi` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-video-stabilization` | Cinematic Camera and Movement | `python_orchestrator` | `ffmpeg, ffprobe, opencv-python, fastapi` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-rotoscoping` | VFX and Compositing | `blender_or_webgl` | `blender, three, ffmpeg` | `filesystem.read, filesystem.write, process.blender` | 2.0.0 | verified |
| `filmcraft-background-removal` | VFX and Compositing | `blender_or_webgl` | `blender, three, ffmpeg` | `filesystem.read, filesystem.write, process.blender` | 2.0.0 | verified |
| `filmcraft-green-screen-keying` | VFX and Compositing | `blender_or_webgl` | `blender, three, ffmpeg` | `filesystem.read, filesystem.write, process.blender` | 2.0.0 | verified |
| `filmcraft-object-removal` | VFX and Compositing | `blender_or_webgl` | `blender, three, ffmpeg` | `filesystem.read, filesystem.write, process.blender` | 2.0.0 | verified |
| `filmcraft-planar-tracking` | VFX and Compositing | `blender_or_webgl` | `blender, three, ffmpeg` | `filesystem.read, filesystem.write, process.blender` | 2.0.0 | verified |
| `filmcraft-screen-replacement` | VFX and Compositing | `blender_or_webgl` | `blender, three, ffmpeg` | `filesystem.read, filesystem.write, process.blender` | 2.0.0 | verified |
| `filmcraft-depth-estimation` | VFX and Compositing | `blender_or_webgl` | `blender, three, ffmpeg` | `filesystem.read, filesystem.write, process.blender` | 2.0.0 | verified |
| `filmcraft-particle-effects` | VFX and Compositing | `blender_or_webgl` | `blender, three, ffmpeg` | `filesystem.read, filesystem.write, process.blender` | 2.0.0 | verified |
| `filmcraft-cinematic-lighting-effects` | VFX and Compositing | `blender_or_webgl` | `blender, three, ffmpeg` | `filesystem.read, filesystem.write, process.blender` | 2.0.0 | verified |
| `filmcraft-layer-compositing` | VFX and Compositing | `blender_or_webgl` | `blender, three, ffmpeg` | `filesystem.read, filesystem.write, process.blender` | 2.0.0 | verified |
| `filmcraft-colour-management` | Professional Colour Grading | `python_ffmpeg_lut` | `ffmpeg, numpy, opencv-python` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-white-balance` | Professional Colour Grading | `python_ffmpeg_lut` | `ffmpeg, numpy, opencv-python` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-exposure-correction` | Professional Colour Grading | `python_ffmpeg_lut` | `ffmpeg, numpy, opencv-python` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-shot-colour-matching` | Professional Colour Grading | `python_ffmpeg_lut` | `ffmpeg, numpy, opencv-python` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-skin-tone-preservation` | Professional Colour Grading | `python_ffmpeg_lut` | `ffmpeg, numpy, opencv-python` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-lut-management` | Professional Colour Grading | `python_ffmpeg_lut` | `ffmpeg, numpy, opencv-python` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-film-emulation` | Professional Colour Grading | `python_ffmpeg_lut` | `ffmpeg, numpy, opencv-python` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-selective-colour` | Professional Colour Grading | `python_ffmpeg_lut` | `ffmpeg, numpy, opencv-python` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-hdr-sdr-conversion` | Professional Colour Grading | `python_ffmpeg_lut` | `ffmpeg, numpy, opencv-python` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-cinematic-grade-selection` | Professional Colour Grading | `python_ffmpeg_lut` | `ffmpeg, numpy, opencv-python` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-ai-image-upscaling` | Image and Video Restoration | `python_orchestrator` | `ffmpeg, ffprobe, opencv-python, fastapi` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-ai-video-upscaling` | Image and Video Restoration | `python_orchestrator` | `ffmpeg, ffprobe, opencv-python, fastapi` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-video-denoising` | Image and Video Restoration | `python_orchestrator` | `ffmpeg, ffprobe, opencv-python, fastapi` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-image-deblurring` | Image and Video Restoration | `python_orchestrator` | `ffmpeg, ffprobe, opencv-python, fastapi` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-compression-cleanup` | Image and Video Restoration | `python_orchestrator` | `ffmpeg, ffprobe, opencv-python, fastapi` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-deinterlacing` | Image and Video Restoration | `python_orchestrator` | `ffmpeg, ffprobe, opencv-python, fastapi` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-flicker-removal` | Image and Video Restoration | `python_orchestrator` | `ffmpeg, ffprobe, opencv-python, fastapi` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-face-detail-preservation` | Image and Video Restoration | `python_orchestrator` | `ffmpeg, ffprobe, opencv-python, fastapi` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-old-footage-restoration` | Image and Video Restoration | `python_orchestrator` | `ffmpeg, ffprobe, opencv-python, fastapi` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-smart-reframing` | Image and Video Restoration | `python_orchestrator` | `ffmpeg, ffprobe, opencv-python, fastapi` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-dialogue-isolation` | Audio Engineering and Sound Design | `python_audio_engine` | `ffmpeg, librosa, soundfile, kokoro-onnx` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-audio-denoising` | Audio Engineering and Sound Design | `python_audio_engine` | `ffmpeg, librosa, soundfile, kokoro-onnx` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-reverb-reduction` | Audio Engineering and Sound Design | `python_audio_engine` | `ffmpeg, librosa, soundfile, kokoro-onnx` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-audio-equalization` | Audio Engineering and Sound Design | `python_audio_engine` | `ffmpeg, librosa, soundfile, kokoro-onnx` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-dynamic-compression` | Audio Engineering and Sound Design | `python_audio_engine` | `ffmpeg, librosa, soundfile, kokoro-onnx` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-deessing` | Audio Engineering and Sound Design | `python_audio_engine` | `ffmpeg, librosa, soundfile, kokoro-onnx` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-loudness-mastering` | Audio Engineering and Sound Design | `python_audio_engine` | `ffmpeg, librosa, soundfile, kokoro-onnx` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-audio-ducking` | Audio Engineering and Sound Design | `python_audio_engine` | `ffmpeg, librosa, soundfile, kokoro-onnx` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-spatial-sound-design` | Audio Engineering and Sound Design | `python_audio_engine` | `ffmpeg, librosa, soundfile, kokoro-onnx` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-multitrack-audio-mixing` | Audio Engineering and Sound Design | `python_audio_engine` | `ffmpeg, librosa, soundfile, kokoro-onnx` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-ai-narrator` | AI Voice Generation and Dubbing | `python_audio_engine` | `ffmpeg, librosa, soundfile, kokoro-onnx` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-multilingual-tts` | AI Voice Generation and Dubbing | `python_audio_engine` | `ffmpeg, librosa, soundfile, kokoro-onnx` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-hindi-voice-generation` | AI Voice Generation and Dubbing | `python_audio_engine` | `ffmpeg, librosa, soundfile, kokoro-onnx` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-hinglish-narration` | AI Voice Generation and Dubbing | `python_audio_engine` | `ffmpeg, librosa, soundfile, kokoro-onnx` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-authorized-voice-cloning` | AI Voice Generation and Dubbing | `python_audio_engine` | `ffmpeg, librosa, soundfile, kokoro-onnx` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-emotional-voice-direction` | AI Voice Generation and Dubbing | `python_audio_engine` | `ffmpeg, librosa, soundfile, kokoro-onnx` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-multi-speaker-dialogue` | AI Voice Generation and Dubbing | `python_audio_engine` | `ffmpeg, librosa, soundfile, kokoro-onnx` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-automatic-dubbing` | AI Voice Generation and Dubbing | `python_audio_engine` | `ffmpeg, librosa, soundfile, kokoro-onnx` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-voice-consistency` | AI Voice Generation and Dubbing | `python_audio_engine` | `ffmpeg, librosa, soundfile, kokoro-onnx` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-pronunciation-control` | AI Voice Generation and Dubbing | `python_audio_engine` | `ffmpeg, librosa, soundfile, kokoro-onnx` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-beat-synchronized-editing` | Music and Audio Synchronization | `python_audio_engine` | `ffmpeg, librosa, soundfile, kokoro-onnx` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-music-tempo-analysis` | Music and Audio Synchronization | `python_audio_engine` | `ffmpeg, librosa, soundfile, kokoro-onnx` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-music-mood-matching` | Music and Audio Synchronization | `python_audio_engine` | `ffmpeg, librosa, soundfile, kokoro-onnx` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-music-stem-separation` | Music and Audio Synchronization | `python_audio_engine` | `ffmpeg, librosa, soundfile, kokoro-onnx` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-cinematic-sound-effects` | Music and Audio Synchronization | `python_audio_engine` | `ffmpeg, librosa, soundfile, kokoro-onnx` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-foley-design` | Music and Audio Synchronization | `python_audio_engine` | `ffmpeg, librosa, soundfile, kokoro-onnx` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-adaptive-music-editing` | Music and Audio Synchronization | `python_audio_engine` | `ffmpeg, librosa, soundfile, kokoro-onnx` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-ambient-soundscape` | Music and Audio Synchronization | `python_audio_engine` | `ffmpeg, librosa, soundfile, kokoro-onnx` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-audio-transition-design` | Music and Audio Synchronization | `python_audio_engine` | `ffmpeg, librosa, soundfile, kokoro-onnx` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-music-licence-validation` | Music and Audio Synchronization | `python_audio_engine` | `ffmpeg, librosa, soundfile, kokoro-onnx` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-word-level-captions` | Captions, Graphics and Accessibility | `python_whisperx` | `faster-whisper, ffmpeg, pysrt` | `filesystem.read, filesystem.write` | 2.0.0 | verified |
| `filmcraft-animated-subtitles` | Captions, Graphics and Accessibility | `python_whisperx` | `faster-whisper, ffmpeg, pysrt` | `filesystem.read, filesystem.write` | 2.0.0 | verified |
| `filmcraft-multilingual-subtitles` | Captions, Graphics and Accessibility | `python_whisperx` | `faster-whisper, ffmpeg, pysrt` | `filesystem.read, filesystem.write` | 2.0.0 | verified |
| `filmcraft-speaker-diarization` | Captions, Graphics and Accessibility | `python_whisperx` | `faster-whisper, ffmpeg, pysrt` | `filesystem.read, filesystem.write` | 2.0.0 | verified |
| `filmcraft-caption-safe-zones` | Captions, Graphics and Accessibility | `python_whisperx` | `faster-whisper, ffmpeg, pysrt` | `filesystem.read, filesystem.write` | 2.0.0 | verified |
| `filmcraft-accessibility-captions` | Captions, Graphics and Accessibility | `python_whisperx` | `faster-whisper, ffmpeg, pysrt` | `filesystem.read, filesystem.write` | 2.0.0 | verified |
| `filmcraft-automatic-chapter-markers` | Captions, Graphics and Accessibility | `python_whisperx` | `faster-whisper, ffmpeg, pysrt` | `filesystem.read, filesystem.write` | 2.0.0 | verified |
| `filmcraft-infographic-design` | Captions, Graphics and Accessibility | `python_whisperx` | `faster-whisper, ffmpeg, pysrt` | `filesystem.read, filesystem.write` | 2.0.0 | verified |
| `filmcraft-brand-consistency` | Captions, Graphics and Accessibility | `python_whisperx` | `faster-whisper, ffmpeg, pysrt` | `filesystem.read, filesystem.write` | 2.0.0 | verified |
| `filmcraft-thumbnail-generation` | Captions, Graphics and Accessibility | `python_whisperx` | `faster-whisper, ffmpeg, pysrt` | `filesystem.read, filesystem.write` | 2.0.0 | verified |
| `filmcraft-proxy-generation` | Rendering and Infrastructure | `python_orchestrator` | `ffmpeg, ffprobe, opencv-python, fastapi` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-distributed-rendering` | Rendering and Infrastructure | `python_orchestrator` | `ffmpeg, ffprobe, opencv-python, fastapi` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-gpu-rendering` | Rendering and Infrastructure | `python_orchestrator` | `ffmpeg, ffprobe, opencv-python, fastapi` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-cpu-rendering` | Rendering and Infrastructure | `python_orchestrator` | `ffmpeg, ffprobe, opencv-python, fastapi` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-chunk-based-rendering` | Rendering and Infrastructure | `python_orchestrator` | `ffmpeg, ffprobe, opencv-python, fastapi` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-checkpoint-recovery` | Rendering and Infrastructure | `python_orchestrator` | `ffmpeg, ffprobe, opencv-python, fastapi` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-intermediate-caching` | Rendering and Infrastructure | `python_orchestrator` | `ffmpeg, ffprobe, opencv-python, fastapi` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-memory-optimization` | Rendering and Infrastructure | `python_orchestrator` | `ffmpeg, ffprobe, opencv-python, fastapi` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-format-conversion` | Rendering and Infrastructure | `python_orchestrator` | `ffmpeg, ffprobe, opencv-python, fastapi` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-master-export` | Rendering and Infrastructure | `python_orchestrator` | `ffmpeg, ffprobe, opencv-python, fastapi` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-autonomous-director` | Automation and Quality Assurance | `python_orchestrator` | `ffmpeg, ffprobe, opencv-python, fastapi` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-dynamic-skill-router` | Automation and Quality Assurance | `python_orchestrator` | `ffmpeg, ffprobe, opencv-python, fastapi` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-self-critique-editor` | Automation and Quality Assurance | `python_orchestrator` | `ffmpeg, ffprobe, opencv-python, fastapi` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-visual-quality-inspection` | Automation and Quality Assurance | `python_orchestrator` | `ffmpeg, ffprobe, opencv-python, fastapi` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-audio-quality-inspection` | Automation and Quality Assurance | `python_orchestrator` | `ffmpeg, ffprobe, opencv-python, fastapi` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-temporal-consistency` | Automation and Quality Assurance | `python_orchestrator` | `ffmpeg, ffprobe, opencv-python, fastapi` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-editing-regression-tests` | Automation and Quality Assurance | `python_orchestrator` | `ffmpeg, ffprobe, opencv-python, fastapi` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-resource-budgeting` | Automation and Quality Assurance | `python_orchestrator` | `ffmpeg, ffprobe, opencv-python, fastapi` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-final-delivery-package` | Automation and Quality Assurance | `python_orchestrator` | `ffmpeg, ffprobe, opencv-python, fastapi` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `filmcraft-production-memory` | Automation and Quality Assurance | `python_orchestrator` | `ffmpeg, ffprobe, opencv-python, fastapi` | `filesystem.read, filesystem.write, process.ffmpeg` | 2.0.0 | verified |
| `reanimate` | EXTERNAL-UPSTREAM | `adapter_bridge` | `python, node` | `filesystem.read, filesystem.write` | 1.0.0 | verified |
| `motion-design` | EXTERNAL-UPSTREAM | `adapter_bridge` | `python, node` | `filesystem.read, filesystem.write` | 1.0.0 | verified |
| `huashu-art-motion` | EXTERNAL-UPSTREAM | `adapter_bridge` | `python, node` | `filesystem.read, filesystem.write` | 1.0.0 | verified |
| `anidoodle` | EXTERNAL-UPSTREAM | `adapter_bridge` | `python, node` | `filesystem.read, filesystem.write` | 1.0.0 | verified |
| `cinetic` | EXTERNAL-UPSTREAM | `adapter_bridge` | `python, node` | `filesystem.read, filesystem.write` | 1.0.0 | verified |
| `motionmaxxing` | EXTERNAL-UPSTREAM | `adapter_bridge` | `python, node` | `filesystem.read, filesystem.write` | 1.0.0 | verified |
| `remotion-best-practices` | EXTERNAL-UPSTREAM | `adapter_bridge` | `python, node` | `filesystem.read, filesystem.write` | 1.0.0 | verified |
| `youtube-clipper` | EXTERNAL-UPSTREAM | `adapter_bridge` | `python, node` | `filesystem.read, filesystem.write` | 1.0.0 | verified |
| `lxgic-clipper` | EXTERNAL-UPSTREAM | `adapter_bridge` | `python, node` | `filesystem.read, filesystem.write` | 1.0.0 | verified |
| `openshorts` | EXTERNAL-UPSTREAM | `adapter_bridge` | `python, node` | `filesystem.read, filesystem.write` | 1.0.0 | verified |
| `clipsai` | EXTERNAL-UPSTREAM | `adapter_bridge` | `python, node` | `filesystem.read, filesystem.write` | 1.0.0 | verified |
| `filmcraft-youtube-livestream-clipper` | EXTERNAL-UPSTREAM | `adapter_bridge` | `python, node` | `filesystem.read, filesystem.write` | 2.0.0 | verified |
| `versapyx-mcp-bridge` | EXTERNAL-UPSTREAM | `mcp_stdio` | `mcp, fastapi, sqlite3` | `filesystem.read, filesystem.write, project.mutate` | 2.0.0 | verified |
| `lemo-opuscar` | EXTERNAL-UPSTREAM | `procedural_spec_engine` | `remotion, three, gsap` | `filesystem.read, filesystem.write` | 1.0.0 | verified |
| `zonos3-mini` | EXTERNAL-UPSTREAM | `rest_api_bridge` | `urllib3, soundfile` | `filesystem.read, filesystem.write, network.localhost` | 0.1.0 | verified |
| `unslop` | EXTERNAL-UPSTREAM | `node_playwright` | `playwright, chromium` | `filesystem.read, filesystem.write, network.http` | 1.0.0 | verified |
| `framecap` | EXTERNAL-UPSTREAM | `local_web_studio` | `ffmpeg, pysrt` | `filesystem.read, filesystem.write` | 1.0.0 | verified |
| `yt-dlp` | EXTERNAL-UPSTREAM | `python_subprocess` | `yt-dlp, ffmpeg, node` | `filesystem.read, filesystem.write, network.http` | 2026.03 | verified |
| `autoclip` | EXTERNAL-UPSTREAM | `python_bridge` | `ffmpeg, whisper, pyscenedetect` | `filesystem.read, filesystem.write, process.ffmpeg` | 1.0.0 | verified |
| `postiz` | EXTERNAL-UPSTREAM | `rest_api_bridge` | `urllib3, ffmpeg` | `filesystem.read, network.http, approval.required` | 1.0.0 | verified |
| `blender-addon-development` | EXTERNAL-UPSTREAM | `blender_headless` | `blender-5.3.0, bpy` | `filesystem.read, filesystem.write, process.blender` | 1.0.0 | verified |
| `blender-animation` | EXTERNAL-UPSTREAM | `blender_headless` | `blender-5.3.0, bpy` | `filesystem.read, filesystem.write, process.blender` | 1.0.0 | verified |
| `blender-asset-qa` | EXTERNAL-UPSTREAM | `blender_headless` | `blender-5.3.0, bpy` | `filesystem.read, filesystem.write, process.blender` | 1.0.0 | verified |
| `blender-character-rigging` | EXTERNAL-UPSTREAM | `blender_headless` | `blender-5.3.0, bpy` | `filesystem.read, filesystem.write, process.blender` | 1.0.0 | verified |
| `blender-clothing` | EXTERNAL-UPSTREAM | `blender_headless` | `blender-5.3.0, bpy` | `filesystem.read, filesystem.write, process.blender` | 1.0.0 | verified |
| `blender-core` | EXTERNAL-UPSTREAM | `blender_headless` | `blender-5.3.0, bpy` | `filesystem.read, filesystem.write, process.blender` | 1.0.0 | verified |
| `blender-environment-kits` | EXTERNAL-UPSTREAM | `blender_headless` | `blender-5.3.0, bpy` | `filesystem.read, filesystem.write, process.blender` | 1.0.0 | verified |
| `blender-export-pipelines` | EXTERNAL-UPSTREAM | `blender_headless` | `blender-5.3.0, bpy` | `filesystem.read, filesystem.write, process.blender` | 1.0.0 | verified |
| `blender-facial-shapekeys` | EXTERNAL-UPSTREAM | `blender_headless` | `blender-5.3.0, bpy` | `filesystem.read, filesystem.write, process.blender` | 1.0.0 | verified |
| `blender-game-optimization` | EXTERNAL-UPSTREAM | `blender_headless` | `blender-5.3.0, bpy` | `filesystem.read, filesystem.write, process.blender` | 1.0.0 | verified |
| `blender-geometry-nodes` | EXTERNAL-UPSTREAM | `blender_headless` | `blender-5.3.0, bpy` | `filesystem.read, filesystem.write, process.blender` | 1.0.0 | verified |
| `blender-hair-grooming` | EXTERNAL-UPSTREAM | `blender_headless` | `blender-5.3.0, bpy` | `filesystem.read, filesystem.write, process.blender` | 1.0.0 | verified |
| `blender-hardsurface-modeling` | EXTERNAL-UPSTREAM | `blender_headless` | `blender-5.3.0, bpy` | `filesystem.read, filesystem.write, process.blender` | 1.0.0 | verified |
| `blender-lighting-lookdev` | EXTERNAL-UPSTREAM | `blender_headless` | `blender-5.3.0, bpy` | `filesystem.read, filesystem.write, process.blender` | 1.0.0 | verified |
| `blender-pbr-materials` | EXTERNAL-UPSTREAM | `blender_headless` | `blender-5.3.0, bpy` | `filesystem.read, filesystem.write, process.blender` | 1.0.0 | verified |
| `blender-pipeline-automation` | EXTERNAL-UPSTREAM | `blender_headless` | `blender-5.3.0, bpy` | `filesystem.read, filesystem.write, process.blender` | 1.0.0 | verified |
| `blender-rendering` | EXTERNAL-UPSTREAM | `blender_headless` | `blender-5.3.0, bpy` | `filesystem.read, filesystem.write, process.blender` | 1.0.0 | verified |
| `blender-retopology-uv` | EXTERNAL-UPSTREAM | `blender_headless` | `blender-5.3.0, bpy` | `filesystem.read, filesystem.write, process.blender` | 1.0.0 | verified |
| `blender-scene-setup` | EXTERNAL-UPSTREAM | `blender_headless` | `blender-5.3.0, bpy` | `filesystem.read, filesystem.write, process.blender` | 1.0.0 | verified |
| `blender-sculpting` | EXTERNAL-UPSTREAM | `blender_headless` | `blender-5.3.0, bpy` | `filesystem.read, filesystem.write, process.blender` | 1.0.0 | verified |
| `blender-simulation` | EXTERNAL-UPSTREAM | `blender_headless` | `blender-5.3.0, bpy` | `filesystem.read, filesystem.write, process.blender` | 1.0.0 | verified |
| `blender-stylized-npr` | EXTERNAL-UPSTREAM | `blender_headless` | `blender-5.3.0, bpy` | `filesystem.read, filesystem.write, process.blender` | 1.0.0 | verified |
| `blender-texture-baking` | EXTERNAL-UPSTREAM | `blender_headless` | `blender-5.3.0, bpy` | `filesystem.read, filesystem.write, process.blender` | 1.0.0 | verified |
| `blender-texturing` | EXTERNAL-UPSTREAM | `blender_headless` | `blender-5.3.0, bpy` | `filesystem.read, filesystem.write, process.blender` | 1.0.0 | verified |
| `blender-time-of-day` | EXTERNAL-UPSTREAM | `blender_headless` | `blender-5.3.0, bpy` | `filesystem.read, filesystem.write, process.blender` | 1.0.0 | verified |
| `blender-video-editing` | EXTERNAL-UPSTREAM | `blender_headless` | `blender-5.3.0, bpy` | `filesystem.read, filesystem.write, process.blender` | 1.0.0 | verified |
| `blender-weather-fx` | EXTERNAL-UPSTREAM | `blender_headless` | `blender-5.3.0, bpy` | `filesystem.read, filesystem.write, process.blender` | 1.0.0 | verified |
| `blender-workflow-recipes` | EXTERNAL-UPSTREAM | `blender_headless` | `blender-5.3.0, bpy` | `filesystem.read, filesystem.write, process.blender` | 1.0.0 | verified |
