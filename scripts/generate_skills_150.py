"""Generate all 150 FilmCraft 2.0 Antigravity skills, register cloned upstream skills, and build SKILL_REGISTRY.json."""
from __future__ import annotations

import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = ROOT / ".agents" / "skills"

CATEGORIES = [
    ("A", "Creative Direction and Storytelling", [
        ("filmcraft-creative-brief-analysis", "Interpret user editing requirements, creative intent, constraints, and delivery goals."),
        ("filmcraft-audience-analysis", "Adapt editorial tone, pacing, typography, and visual energy to the intended target audience."),
        ("filmcraft-narrative-architecture", "Structure compelling multi-act video narratives from raw unorganized assets."),
        ("filmcraft-emotional-arc", "Design intentional emotional progression, tension, and payoff throughout a video."),
        ("filmcraft-storyboard-generation", "Generate structured shot-by-shot visual storyboards aligned to narrative beats."),
        ("filmcraft-shot-list-planning", "Determine optimal shot selection and wide/medium/close-up sequencing."),
        ("filmcraft-visual-language", "Maintain consistent typography, palette, framing, and motion identity across scenes."),
        ("filmcraft-reference-style-analysis", "Analyse supplied reference footage for pacing, cut cadence, and editorial principles without copying assets."),
        ("filmcraft-hook-engineering", "Craft high-retention opening 2-5 second visual and narrative hooks."),
        ("filmcraft-retention-editing", "Sustain viewer engagement via motivated pacing and visual variety without random distractions."),
    ]),
    ("B", "Raw Footage Intelligence", [
        ("filmcraft-media-ingestion", "Import, fingerprint, and non-destructively organize large raw media folders."),
        ("filmcraft-metadata-extraction", "Extract codecs, frame rates, resolutions, color metadata, device models, and timestamps."),
        ("filmcraft-automatic-shot-detection", "Detect hard cuts and scene boundaries using histogram and PySceneDetect analysis."),
        ("filmcraft-semantic-video-search", "Search raw footage collections using natural-language queries and indexed tags/embeddings."),
        ("filmcraft-object-detection", "Identify salient subjects, people, laptops, stages, and key visual elements."),
        ("filmcraft-subject-tracking", "Track primary subjects across frames for centered reframing without cropping faces."),
        ("filmcraft-duplicate-detection", "Detect duplicate and near-duplicate shots using perceptual dHash similarity."),
        ("filmcraft-blur-detection", "Score Laplacian frame sharpness to flag out-of-focus or motion-blurred footage."),
        ("filmcraft-camera-shake-analysis", "Measure optical flow instability to detect excessive handheld camera shake."),
        ("filmcraft-footage-quality-ranking", "Rank raw clips using the 10-factor editorial scoring matrix."),
    ]),
    ("C", "Professional Video Editing", [
        ("filmcraft-intelligent-rough-cut", "Assemble the initial story-aligned rough cut automatically."),
        ("filmcraft-fine-cut-editor", "Refine cut placement, shot durations, and rhythmic flow."),
        ("filmcraft-frame-accurate-trimming", "Execute frame-accurate trimming using integer tick math (254,016,000,000 ticks/sec)."),
        ("filmcraft-match-cut", "Create visually and narratively motivated match cuts between related compositions."),
        ("filmcraft-j-cut", "Lead into incoming scenes by introducing dialogue or ambience ahead of the picture cut."),
        ("filmcraft-l-cut", "Carry dialogue smoothly across outgoing picture transitions into supporting B-roll."),
        ("filmcraft-multicam-editor", "Synchronize and switch multiple camera angles via audio cross-correlation."),
        ("filmcraft-continuity-editor", "Preserve spatial, temporal, audio, and color continuity across edits."),
        ("filmcraft-broll-placement", "Insert supporting B-roll over narration or interviews without meaningless filler."),
        ("filmcraft-montage-editor", "Construct cohesive rhythmic montage sequences aligned to musical structure."),
    ]),
    ("D", "Long-Form and Documentary Editing", [
        ("filmcraft-long-form-director", "Manage 30-120 minute long-form productions using hierarchical Act/Chapter/Scene planning."),
        ("filmcraft-chapter-generation", "Segment long scripts and raw footage into coherent named chapters."),
        ("filmcraft-documentary-storytelling", "Structure fact-accurate documentary narratives from interviews and archival media."),
        ("filmcraft-interview-assembly", "Clean, assemble, and preserve authentic meaning in interview footage."),
        ("filmcraft-transcript-based-editing", "Edit spoken video directly from searchable word-level transcripts."),
        ("filmcraft-topic-segmentation", "Detect topic boundaries across long recordings and panel discussions."),
        ("filmcraft-context-memory", "Preserve narrative decisions, style tokens, and continuity notes across chapters."),
        ("filmcraft-narrative-consistency", "Prevent contradictions, repeated shots, and continuity breaks in multi-chapter films."),
        ("filmcraft-long-form-pacing", "Balance exposition, emotional breathers, and B-roll density over long runtimes."),
        ("filmcraft-episode-assembly", "Concatenate independently checkpointed chapters with verified stream parity."),
    ]),
    ("E", "Advanced Motion Graphics", [
        ("filmcraft-kinetic-typography", "Animate expressive display typography with anticipation, stagger, and settle easing."),
        ("filmcraft-animated-title-sequences", "Generate custom opening title sequences matching preset identity."),
        ("filmcraft-lower-third-design", "Design clean speaker, role, and location lower-third graphics inside safe margins."),
        ("filmcraft-logo-animation", "Produce brand logo reveal stings without distorting original brand marks."),
        ("filmcraft-shape-morphing", "Animate vector geometric transitions and masked shape reveals."),
        ("filmcraft-path-animation", "Animate graphic elements cleanly along deterministic motion paths."),
        ("filmcraft-parallax-animation", "Create layered 2.5D depth and motion from still photographs."),
        ("filmcraft-data-visualization-motion", "Animate charts, KPI counters, and Manim/D3 technical visualizations."),
        ("filmcraft-editorial-motion-design", "Create Vox/documentary-inspired editorial callouts and highlight annotations."),
        ("filmcraft-ui-animation", "Animate browser mockups, SaaS dashboards, and cursor spotlights."),
    ]),
    ("F", "Cinematic Camera and Movement", [
        ("filmcraft-virtual-camera", "Simulate controlled camera framing and subtle drift on static frames."),
        ("filmcraft-camera-dolly", "Apply smooth push-in and pull-out dolly motion curves."),
        ("filmcraft-orbit-camera", "Generate controlled 3D orbital camera sweeps in Three.js/Blender scenes."),
        ("filmcraft-cinematic-zoom", "Execute motivated focal zooms without harsh digital snapping."),
        ("filmcraft-velocity-editing", "Synchronize clip playback velocity shifts with musical energy."),
        ("filmcraft-speed-ramping", "Apply smooth variable-speed transitions across action segments."),
        ("filmcraft-optical-flow", "Estimate dense frame-to-frame motion vectors via OpenCV Farneback optical flow."),
        ("filmcraft-frame-interpolation", "Generate intermediate frames for smooth slow-motion when beneficial."),
        ("filmcraft-motion-blur", "Apply subtle optical motion blur on rapid pans and kinetic typography."),
        ("filmcraft-video-stabilization", "Apply deshake/vidstab stabilization only when shake analysis warrants it."),
    ]),
    ("G", "VFX and Compositing", [
        ("filmcraft-rotoscoping", "Isolate foreground subjects for layered typography and depth compositing."),
        ("filmcraft-background-removal", "Generate clean foreground matte masks for studio/presenter overlays."),
        ("filmcraft-green-screen-keying", "Perform clean chroma-key spill-suppressed compositing."),
        ("filmcraft-object-removal", "Remove distracting edge artifacts or minor blemishes cleanly where feasible."),
        ("filmcraft-planar-tracking", "Track flat screen surfaces and architectural planes for graphic inserts."),
        ("filmcraft-screen-replacement", "Composite UI demos cleanly onto tracked device screens."),
        ("filmcraft-depth-estimation", "Estimate depth maps for subtle parallax and atmospheric separation."),
        ("filmcraft-particle-effects", "Render story-appropriate Three.Quarks embers, sparks, and atmospheric motes."),
        ("filmcraft-cinematic-lighting-effects", "Add restrained bloom, specular sweeps, and directional light leaks."),
        ("filmcraft-layer-compositing", "Composite foregrounds, grades, particles, and graphics in linear/clean blend stacks."),
    ]),
    ("H", "Professional Colour Grading", [
        ("filmcraft-colour-management", "Enforce consistent Rec.709/sRGB working and delivery color spaces."),
        ("filmcraft-white-balance", "Neutralize color temperature casts across mixed lighting footage."),
        ("filmcraft-exposure-correction", "Recover highlights and lift crushed shadows safely."),
        ("filmcraft-shot-colour-matching", "Match luminance and color balance across multi-camera clips."),
        ("filmcraft-skin-tone-preservation", "Protect natural skin-tone hue vectors under stylized LUT transforms."),
        ("filmcraft-lut-management", "Generate, validate, and apply deterministic .cube 3D LUTs."),
        ("filmcraft-film-emulation", "Apply organic halation, roll-off, and fine 35mm film grain."),
        ("filmcraft-selective-colour", "Isolate and refine targeted hue/saturation bands cleanly."),
        ("filmcraft-hdr-sdr-conversion", "Tone-map wide/high-dynamic inputs cleanly to broadcast SDR Rec.709."),
        ("filmcraft-cinematic-grade-selection", "Select and lock one cohesive color preset matching the creative brief."),
    ]),
    ("I", "Image and Video Restoration", [
        ("filmcraft-ai-image-upscaling", "Enhance low-resolution stills conservatively with Lanczos/AI detail recovery."),
        ("filmcraft-ai-video-upscaling", "Upscale sub-HD archival video conservatively when source sharpness permits."),
        ("filmcraft-video-denoising", "Reduce temporal chroma/luma grain with FFmpeg hqdn3d without plastic smoothing."),
        ("filmcraft-image-deblurring", "Apply restrained unsharp/deconvolution recovery on mildly soft stills."),
        ("filmcraft-compression-cleanup", "Mitigate blockiness and mosquito noise on compressed screen/web recordings."),
        ("filmcraft-deinterlacing", "Convert interlaced archival footage cleanly via yadif."),
        ("filmcraft-flicker-removal", "Smooth lighting/exposure flicker across time-lapses and fluorescent shots."),
        ("filmcraft-face-detail-preservation", "Avoid over-sharpening or hallucinating facial features during enhancement."),
        ("filmcraft-old-footage-restoration", "Combine deinterlace, denoise, deflicker, and grade balancing conservatively."),
        ("filmcraft-smart-reframing", "Convert 16:9, 9:16, and 1:1 compositions centered on face/subject saliency."),
    ]),
    ("J", "Audio Engineering and Sound Design", [
        ("filmcraft-dialogue-isolation", "Separate speech cleanly from background clutter before mastering."),
        ("filmcraft-audio-denoising", "Attenuate steady HVAC/room hiss via spectral noise reduction (afftdn)."),
        ("filmcraft-reverb-reduction", "Tighten boomy room recordings cleanly without metallic artifacts."),
        ("filmcraft-audio-equalization", "Shape dialogue warmth and clarity with high-pass and presence EQ."),
        ("filmcraft-dynamic-compression", "Even out spoken dynamic range smoothly with transparent compression."),
        ("filmcraft-deessing", "Tame harsh sibilance in close-mic voiceovers and interviews."),
        ("filmcraft-loudness-mastering", "Master final mixes to target EBU R128 LUFS (-14/-16) and <= -1.5 dBTP."),
        ("filmcraft-audio-ducking", "Automatically sidechain-duck music beds beneath active dialogue and narration."),
        ("filmcraft-spatial-sound-design", "Balance stereo width and atmospheric depth across mix stems."),
        ("filmcraft-multitrack-audio-mixing", "Mix dialogue, narration, music, ambience, and SFX without clipping."),
    ]),
    ("K", "AI Voice Generation and Dubbing", [
        ("filmcraft-ai-narrator", "Generate natural local narration via Kokoro/Piper/local fallback engines."),
        ("filmcraft-multilingual-tts", "Produce multilingual narration respecting script language markers."),
        ("filmcraft-hindi-voice-generation", "Generate natural Hindi narration via local Indic/multilingual speech providers."),
        ("filmcraft-hinglish-narration", "Synthesize natural mixed Hindi-English scripts with clear pronunciation."),
        ("filmcraft-authorized-voice-cloning", "Gate voice cloning strictly behind verified consent metadata and disclosure."),
        ("filmcraft-emotional-voice-direction", "Adjust delivery speed, pitch, pauses, and speaking style per scene."),
        ("filmcraft-multi-speaker-dialogue", "Synthesize multi-voice conversations with consistent speaker assignments."),
        ("filmcraft-automatic-dubbing", "Translate and synchronize dubbed speech segments with original pacing."),
        ("filmcraft-voice-consistency", "Maintain uniform model, timbre, and loudness across long multi-chapter narration."),
        ("filmcraft-pronunciation-control", "Apply pronunciation dictionary rules for acronyms, brand names, and technical terms."),
    ]),
    ("L", "Music and Audio Synchronization", [
        ("filmcraft-beat-synchronized-editing", "Snap picture cuts and motion hits to Librosa beat grids."),
        ("filmcraft-music-tempo-analysis", "Detect BPM, beat timestamps, and onset transients via Librosa."),
        ("filmcraft-music-mood-matching", "Select music tempo and energy matching storyboard emotional arc."),
        ("filmcraft-music-stem-separation", "Separate vocals and instrumental stems when adapting vocal tracks."),
        ("filmcraft-cinematic-sound-effects", "Layer impacts, risers, and whooshes cleanly under key visual transitions."),
        ("filmcraft-foley-design", "Add subtle environmental and UI interaction textures matching on-screen action."),
        ("filmcraft-adaptive-music-editing", "Loop, trim, and fade music cleanly to match exact target duration."),
        ("filmcraft-ambient-soundscape", "Build restrained room-tone and atmospheric beds to glue cuts."),
        ("filmcraft-audio-transition-design", "Smooth audio boundaries with crossfades and pre-lap risers."),
        ("filmcraft-music-licence-validation", "Verify Openverse/local license metadata, attribution, and commercial rights."),
    ]),
    ("M", "Captions, Graphics and Accessibility", [
        ("filmcraft-word-level-captions", "Generate exact word-level timestamps via WhisperX forced alignment."),
        ("filmcraft-animated-subtitles", "Render legible kinetic karaoke/keyword-highlighted captions in Remotion."),
        ("filmcraft-multilingual-subtitles", "Export synchronized English, Hindi, and Hinglish SRT/VTT/JSON captions."),
        ("filmcraft-speaker-diarization", "Label distinct speakers anonymously (Speaker 1/2) without inventing names."),
        ("filmcraft-caption-safe-zones", "Position captions inside platform safe margins avoiding lower thirds and UI."),
        ("filmcraft-accessibility-captions", "Include relevant [music] / [applause] sound cue annotations when helpful."),
        ("filmcraft-automatic-chapter-markers", "Generate YouTube/podcast chapter titles and timestamps automatically."),
        ("filmcraft-infographic-design", "Design clear statistical and educational graphic callouts."),
        ("filmcraft-brand-consistency", "Enforce approved brand logos, typography, and hex palette across every card."),
        ("filmcraft-thumbnail-generation", "Extract and style sharp, representative high-contrast thumbnail frames."),
    ]),
    ("N", "Rendering and Infrastructure", [
        ("filmcraft-proxy-generation", "Generate lightweight H.264 edit proxies in previews/ while keeping raw media untouched."),
        ("filmcraft-distributed-rendering", "Parallelize independent scene/clip renders within RAM and VRAM limits."),
        ("filmcraft-gpu-rendering", "Detect and utilize NVIDIA NVENC / CUDA acceleration when supported."),
        ("filmcraft-cpu-rendering", "Provide reliable libx264/CPU fallback whenever GPU encoding is unavailable."),
        ("filmcraft-chunk-based-rendering", "Render 60-120 minute videos as independently normalized chapter chunks."),
        ("filmcraft-checkpoint-recovery", "Persist chapter checkpoints and resume interrupted renders without restarting."),
        ("filmcraft-intermediate-caching", "Reuse verified intermediate segments, proxies, and LUTs across revisions."),
        ("filmcraft-memory-optimization", "Stream media and bound worker concurrency to prevent OOM on laptops."),
        ("filmcraft-format-conversion", "Transcode across MP4 H.264, H.265, WebM VP9, GIF, and PNG sequences."),
        ("filmcraft-master-export", "Assemble, faststart-mux, and package final delivery masters."),
    ]),
    ("O", "Automation and Quality Assurance", [
        ("filmcraft-autonomous-director", "Coordinate full end-to-end autonomous production across all 10 modes."),
        ("filmcraft-dynamic-skill-router", "Select only required skills and engines for each project brief."),
        ("filmcraft-self-critique-editor", "Audit timeline metrics and trigger targeted repairs before final approval."),
        ("filmcraft-visual-quality-inspection", "Run FFprobe, blackdetect, freezedetect, and OpenCV frame audits."),
        ("filmcraft-audio-quality-inspection", "Audit EBU R128 loudness, true peak clipping, and audio-video sync."),
        ("filmcraft-temporal-consistency", "Check frame-to-frame transition stability and detect unintended flicker."),
        ("filmcraft-editing-regression-tests", "Run automated smoke and integration tests across presets, formats, and modes."),
        ("filmcraft-resource-budgeting", "Estimate render duration, temp disk usage, and API cost prior to execution."),
        ("filmcraft-final-delivery-package", "Bundle master MP4, subtitles, attribution report, QA log, and .fcproj."),
        ("filmcraft-production-memory", "Persist approved local creative preferences and QA lessons safely on disk."),
    ]),
]

SKILL_TEMPLATE = """---
name: {name}
description: {description}
---

# {title}

**Category:** {cat_code} — {cat_name} (`#{num:03d}`)

## Activation Conditions
- Activated dynamically by `filmcraft-dynamic-skill-router` when the editing brief, media metadata, or workflow stage requires **{title_lower}**.
- Can also be invoked directly via `engine/orchestration/skill_exec.py`.

## Supported Inputs
- Structured `TimelineSpec`, `MediaAssetReport[]`, creative brief parameters, or media file paths (`Raw Clips/`, `Raw Images/`, `inputs/`).

## Expected Outputs
- Deterministic JSON diagnostics, updated timeline/storyboard metadata, or validated media artifacts stored under `projects/<project_id>/` or `outputs/`.

## Professional Workflow Instructions
1. Read current hardware mode (`HARDWARE_PROFILE.json` / `engine.hardware.detect_hardware()`) and non-destructive media inventory.
2. Execute the domain logic via `engine.orchestration.skill_exec.execute_skill("{name}", params)` without mutating source files.
3. Validate outputs against FilmCraft quality standards (aspect ratio, safe zones, LUFS, container integrity) before passing downstream.

## Required Tools & Dependencies
- Core: Python `.venv`, `FFmpeg`/`FFprobe`, `OpenCV`, `NumPy`, `Pydantic`.
- Optional per task: `Librosa`, `WhisperX`, `Remotion`, `Three.Quarks`, `Manim`, `Blender 5.3`, `VoiceEngine`.

## Executable Entrypoint
```powershell
.\\.venv\\Scripts\\python.exe -m engine.orchestration.skill_exec {name} '{{"prompt": "Sample brief"}}'
```

## Quality Standards
- Preserve original raw footage and brand logos cleanly.
- Never fabricate missing facts, unsupported installations, or unverified metrics.
- Enforce frame-accurate integer-tick timing (`254,016,000,000` ticks/s) and EBU R128 audio targets.

## Error Handling & Fallback Strategies
- If optional GPU/AI weights are unavailable or VRAM is constrained, automatically switch to CPU/FFmpeg/local-OS fallback and record the fallback in the output metadata.

## Example
- Invoking `{name}` via CLI or Python API returns structured execution telemetry and artifact paths ready for downstream timeline composition.

## Automated Validation Test
```powershell
.\\.venv\\Scripts\\python.exe -m pytest tests/test_filmcraft2_suite.py -k "skills"
```
"""


def register_upstream_repo_skills() -> list[dict[str, str]]:
    """Copy/register SKILL.md folders from cloned Phase 2 repos into .agents/skills/."""
    repos_dir = ROOT / "integrations" / "repos"
    registered = []
    mappings = [
        ("reanimate", repos_dir / "reanimate" / "skills" / "reanimate"),
        ("motion-design", repos_dir / "motion-design-skill" / "skills" / "motion-design"),
        ("huashu-art-motion", repos_dir / "huashu-art-motion"),
        ("anidoodle", repos_dir / "anidoodle" / "skills" / "anidoodle"),
        ("cinetic", repos_dir / "cinetic" / "skills" / "cinetic"),
        ("motionmaxxing", repos_dir / "motionmaxxing"),
        ("remotion-best-practices", repos_dir / "remotion-skills" / "skills" / "remotion-best-practices"),
        ("youtube-clipper", repos_dir / "youtube-clipper-skill"),
        ("lxgic-clipper", repos_dir / "lxgic-clipper"),
    ]
    for skill_name, src in mappings:
        skill_md = src / "SKILL.md"
        if skill_md.exists():
            dst = SKILLS_DIR / skill_name
            dst.mkdir(parents=True, exist_ok=True)
            shutil.copy2(skill_md, dst / "SKILL.md")
            registered.append({"name": skill_name, "source": str(skill_md), "path": str(dst / "SKILL.md"), "origin": "upstream-repo"})

    for custom_name, origin in [
        ("openshorts", "upstream-repo"),
        ("clipsai", "upstream-repo"),
        ("filmcraft-youtube-livestream-clipper", "filmcraft-2.0-addon"),
        ("versapyx-mcp-bridge", "versapyx-studio"),
        ("lemo-opuscar", "upstream-repo"),
        ("zonos3-mini", "upstream-repo"),
        ("unslop", "upstream-repo"),
        ("framecap", "upstream-repo"),
        ("yt-dlp", "upstream-repo"),
        ("autoclip", "upstream-repo"),
        ("postiz", "upstream-repo"),
    ]:
        custom_md = SKILLS_DIR / custom_name / "SKILL.md"
        if custom_md.exists():
            registered.append({"name": custom_name, "source": str(custom_md), "path": str(custom_md), "origin": origin})

    # Also register key Blender 5.3 skills from blender-skills
    bl_skills_root = repos_dir / "blender-skills" / "skills"
    if bl_skills_root.exists():
        for sub in sorted(bl_skills_root.iterdir()):
            s_md = sub / "SKILL.md"
            if sub.is_dir() and s_md.exists():
                dst = SKILLS_DIR / sub.name
                dst.mkdir(parents=True, exist_ok=True)
                shutil.copy2(s_md, dst / "SKILL.md")
                registered.append({"name": sub.name, "source": str(s_md), "path": str(dst / "SKILL.md"), "origin": "blender-skills"})
    return registered


def main() -> None:
    SKILLS_DIR.mkdir(parents=True, exist_ok=True)
    registry_entries = []

    # 1. Include existing 14 core FilmCraft 1.0 skills
    core_14 = [
        "filmcraft-master-director",
        "filmcraft-media-analysis",
        "filmcraft-video-editor",
        "filmcraft-motion-design",
        "filmcraft-cinematic-vfx",
        "filmcraft-color-grading",
        "filmcraft-audio-engine",
        "filmcraft-caption-engine",
        "filmcraft-storyboard",
        "filmcraft-remotion",
        "filmcraft-blender",
        "filmcraft-ffmpeg",
        "filmcraft-quality-assurance",
        "filmcraft-final-export",
    ]
    for cname in core_14:
        p = SKILLS_DIR / cname / "SKILL.md"
        if p.exists():
            registry_entries.append({
                "id": cname,
                "category": "CORE",
                "origin": "filmcraft-1.0",
                "skill_path": str(p.relative_to(ROOT)).replace("\\", "/"),
                "entrypoint": "engine.orchestration.skill_exec:execute_skill",
                "status": "functional",
            })

    # 2. Generate all 150 FilmCraft 2.0 specialized skills
    num = 1
    for cat_code, cat_name, items in CATEGORIES:
        for s_name, desc in items:
            s_dir = SKILLS_DIR / s_name
            s_dir.mkdir(parents=True, exist_ok=True)
            title = s_name.replace("filmcraft-", "").replace("-", " ").title()
            content = SKILL_TEMPLATE.format(
                name=s_name,
                description=desc,
                title=f"FilmCraft {title}",
                title_lower=title.lower(),
                cat_code=cat_code,
                cat_name=cat_name,
                num=num,
            )
            md_path = s_dir / "SKILL.md"
            md_path.write_text(content, encoding="utf-8")
            registry_entries.append({
                "id": s_name,
                "number": num,
                "category_code": cat_code,
                "category": cat_name,
                "description": desc,
                "origin": "filmcraft-2.0",
                "skill_path": str(md_path.relative_to(ROOT)).replace("\\", "/"),
                "entrypoint": "engine.orchestration.skill_exec:execute_skill",
                "status": "functional",
            })
            num += 1

    # 3. Register upstream skills
    upstream = register_upstream_repo_skills()
    from engine.orchestration.skill_metadata import enrich_skill_entry

    for u in upstream:
        registry_entries.append({
            "id": u["name"],
            "category": "EXTERNAL-UPSTREAM",
            "origin": u["origin"],
            "skill_path": str(Path(u["path"]).relative_to(ROOT)).replace("\\", "/"),
            "entrypoint": "engine.orchestration.skill_exec:execute_skill",
            "status": "registered",
        })

    registry_entries = [enrich_skill_entry(item, ROOT) for item in registry_entries]

    reg_payload = {
        "version": "2.0.0",
        "total_skills": len(registry_entries),
        "core_1_0_count": len(core_14),
        "specialized_2_0_count": num - 1,
        "upstream_count": len(upstream),
        "skills": registry_entries,
    }
    (ROOT / "SKILL_REGISTRY.json").write_text(json.dumps(reg_payload, indent=2), encoding="utf-8")
    print(f"Generated {num - 1} FilmCraft 2.0 skills, preserved {len(core_14)} core skills, registered {len(upstream)} upstream skills. Total={len(registry_entries)}")


if __name__ == "__main__":
    main()
