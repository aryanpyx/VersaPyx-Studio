"""Standardized Skill Metadata Enrichment & Schema Registry Helpers.

Populates rich metadata (version, description, input/output JSON schemas,
dependencies, execution_method, config_options, required_permissions,
resource_requirements, safety_status, entrypoint) for all 212 VersaPyx skills
and safely extracts SKILL.md descriptions without executing untrusted markdown.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

from engine.security import audit_skill_markdown


_DEFAULT_SCHEMAS: dict[str, dict[str, Any]] = {
    "CORE": {
        "execution_method": "python_orchestrator",
        "dependencies": ["ffmpeg", "ffprobe", "opencv-python", "fastapi"],
        "required_permissions": ["filesystem.read", "filesystem.write", "process.ffmpeg"],
        "resource_requirements": {"cpu_cores": 2, "ram_gb": 2.0, "vram_gb": 0.0, "gpu_optional": True},
    },
    "AUDIO & VOICE": {
        "execution_method": "python_audio_engine",
        "dependencies": ["ffmpeg", "librosa", "soundfile", "kokoro-onnx"],
        "required_permissions": ["filesystem.read", "filesystem.write", "process.ffmpeg"],
        "resource_requirements": {"cpu_cores": 2, "ram_gb": 2.0, "vram_gb": 0.0, "gpu_optional": True},
    },
    "VIDEO EDITING": {
        "execution_method": "python_ffmpeg",
        "dependencies": ["ffmpeg", "ffprobe", "opencv-python"],
        "required_permissions": ["filesystem.read", "filesystem.write", "process.ffmpeg"],
        "resource_requirements": {"cpu_cores": 4, "ram_gb": 4.0, "vram_gb": 1.0, "gpu_optional": True},
    },
    "COLOR GRADING": {
        "execution_method": "python_ffmpeg_lut",
        "dependencies": ["ffmpeg", "numpy", "opencv-python"],
        "required_permissions": ["filesystem.read", "filesystem.write", "process.ffmpeg"],
        "resource_requirements": {"cpu_cores": 2, "ram_gb": 2.0, "vram_gb": 1.0, "gpu_optional": True},
    },
    "MOTION DESIGN": {
        "execution_method": "node_remotion_renderer",
        "dependencies": ["node", "remotion", "gsap"],
        "required_permissions": ["filesystem.read", "filesystem.write", "process.node"],
        "resource_requirements": {"cpu_cores": 4, "ram_gb": 4.0, "vram_gb": 1.0, "gpu_optional": True},
    },
    "VFX & 3D": {
        "execution_method": "blender_or_webgl",
        "dependencies": ["blender", "three", "ffmpeg"],
        "required_permissions": ["filesystem.read", "filesystem.write", "process.blender"],
        "resource_requirements": {"cpu_cores": 4, "ram_gb": 4.0, "vram_gb": 2.0, "gpu_optional": True},
    },
    "SUBTITLES & CAPTIONS": {
        "execution_method": "python_whisperx",
        "dependencies": ["faster-whisper", "ffmpeg", "pysrt"],
        "required_permissions": ["filesystem.read", "filesystem.write"],
        "resource_requirements": {"cpu_cores": 2, "ram_gb": 2.0, "vram_gb": 1.0, "gpu_optional": True},
    },
    "CLIPPING & SOCIAL": {
        "execution_method": "python_clipper",
        "dependencies": ["yt-dlp", "ffmpeg", "opencv-python"],
        "required_permissions": ["filesystem.read", "filesystem.write", "network.http", "process.ffmpeg"],
        "resource_requirements": {"cpu_cores": 4, "ram_gb": 3.0, "vram_gb": 1.0, "gpu_optional": True},
    },
    "EXTERNAL-UPSTREAM": {
        "execution_method": "adapter_bridge",
        "dependencies": ["python", "node"],
        "required_permissions": ["filesystem.read", "filesystem.write"],
        "resource_requirements": {"cpu_cores": 2, "ram_gb": 2.0, "vram_gb": 0.0, "gpu_optional": True},
    },
}

_SKILL_OVERRIDES: dict[str, dict[str, Any]] = {
    "yt-dlp": {
        "version": "2026.03",
        "execution_method": "python_subprocess",
        "dependencies": ["yt-dlp", "ffmpeg", "node"],
        "required_permissions": ["filesystem.read", "filesystem.write", "network.http", "process.ffmpeg"],
        "input_schema": {
            "type": "object",
            "required": ["url"],
            "properties": {
                "url": {"type": "string", "format": "uri"},
                "action": {"type": "string", "enum": ["inspect", "download", "subtitles"]},
                "format": {"type": "string", "default": "bestvideo+bestaudio/best"},
            },
        },
        "output_schema": {
            "type": "object",
            "properties": {"title": {"type": "string"}, "file_path": {"type": "string"}, "duration": {"type": "number"}},
        },
    },
    "autoclip": {
        "version": "1.0.0",
        "execution_method": "python_bridge",
        "dependencies": ["ffmpeg", "whisper", "pyscenedetect"],
        "required_permissions": ["filesystem.read", "filesystem.write", "process.ffmpeg"],
    },
    "postiz": {
        "version": "1.0.0",
        "execution_method": "rest_api_bridge",
        "dependencies": ["urllib3", "ffmpeg"],
        "required_permissions": ["filesystem.read", "network.http", "approval.required"],
        "input_schema": {
            "type": "object",
            "required": ["video_path", "caption"],
            "properties": {
                "video_path": {"type": "string"},
                "caption": {"type": "string"},
                "platform": {"type": "string", "default": "youtube"},
                "schedule_at": {"type": "string"},
                "approved": {"type": "boolean", "default": False},
            },
        },
    },
    "unslop": {
        "version": "1.0.0",
        "execution_method": "node_playwright",
        "dependencies": ["playwright", "chromium"],
        "required_permissions": ["filesystem.read", "filesystem.write", "network.http", "process.browser"],
        "input_schema": {
            "type": "object",
            "properties": {
                "url": {"type": "string"},
                "html_path": {"type": "string"},
                "brand_name": {"type": "string"},
            },
        },
    },
    "framecap": {
        "version": "1.0.0",
        "execution_method": "local_web_studio",
        "dependencies": ["ffmpeg", "pysrt"],
        "required_permissions": ["filesystem.read", "filesystem.write"],
    },
    "zonos3-mini": {
        "version": "0.1.0",
        "execution_method": "rest_api_bridge",
        "dependencies": ["urllib3", "soundfile"],
        "required_permissions": ["filesystem.read", "filesystem.write", "network.localhost"],
        "resource_requirements": {"cpu_cores": 4, "ram_gb": 6.0, "vram_gb": 4.0, "gpu_optional": False},
    },
    "lemo-opuscar": {
        "version": "1.0.0",
        "execution_method": "procedural_spec_engine",
        "dependencies": ["remotion", "three", "gsap"],
        "required_permissions": ["filesystem.read", "filesystem.write"],
    },
    "filmcraft-blender": {
        "version": "5.3.0",
        "execution_method": "blender_headless",
        "dependencies": ["blender-5.3.0", "ffmpeg"],
        "required_permissions": ["filesystem.read", "filesystem.write", "process.blender"],
        "resource_requirements": {"cpu_cores": 4, "ram_gb": 4.0, "vram_gb": 2.0, "gpu_optional": True},
    },
    "filmcraft-remotion": {
        "version": "4.0.4",
        "execution_method": "node_remotion_renderer",
        "dependencies": ["node", "remotion", "chromium"],
        "required_permissions": ["filesystem.read", "filesystem.write", "process.node"],
    },
    "versapyx-mcp-bridge": {
        "version": "2.0.0",
        "execution_method": "mcp_stdio",
        "dependencies": ["mcp", "fastapi", "sqlite3"],
        "required_permissions": ["filesystem.read", "filesystem.write", "project.mutate"],
    },
}


def _default_input_schema(skill_id: str, category: str) -> dict[str, Any]:
    if "blender" in skill_id or "3d" in skill_id:
        return {
            "type": "object",
            "properties": {
                "scene_type": {"type": "string", "default": "3d_logo"},
                "text": {"type": "string"},
                "blend_path": {"type": "string"},
                "output_path": {"type": "string"},
            },
        }
    if "voice" in skill_id or "tts" in skill_id or "narration" in skill_id or "dialogue" in skill_id:
        return {
            "type": "object",
            "properties": {
                "text": {"type": "string", "default": "VersaPyx Studio narration sample."},
                "preset": {"type": "string", "default": "documentary_male_en"},
                "language": {"type": "string", "default": "en"},
                "output_path": {"type": "string"},
            },
        }
    if "color" in skill_id or "lut" in skill_id or "grade" in skill_id or "exposure" in skill_id:
        return {
            "type": "object",
            "properties": {
                "input_path": {"type": "string"},
                "preset": {"type": "string", "default": "cinematic_warm"},
                "intensity": {"type": "number", "minimum": 0.0, "maximum": 1.0, "default": 0.85},
            },
        }
    if "clip" in skill_id or "short" in skill_id or "youtube" in skill_id:
        return {
            "type": "object",
            "properties": {
                "url": {"type": "string"},
                "input_path": {"type": "string"},
                "count": {"type": "integer", "minimum": 1, "maximum": 20, "default": 5},
                "aspect": {"type": "string", "enum": ["9:16", "16:9", "1:1"], "default": "9:16"},
            },
        }
    return {
        "type": "object",
        "properties": {
            "project_id": {"type": "string"},
            "input_path": {"type": "string"},
            "prompt": {"type": "string"},
            "options": {"type": "object"},
        },
    }


def _default_output_schema(skill_id: str) -> dict[str, Any]:
    return {
        "type": "object",
        "required": ["skill", "status"],
        "properties": {
            "skill": {"type": "string", "const": skill_id},
            "status": {"type": "string"},
            "output_path": {"type": "string"},
            "artifacts": {"type": "array", "items": {"type": "string"}},
        },
    }


def _human_title(skill_id: str) -> str:
    return " ".join(part.capitalize() for part in skill_id.replace("_", "-").split("-") if part)


def _select_category_defaults(category: str) -> dict[str, Any]:
    up = str(category or "").upper()
    for key, cfg in _DEFAULT_SCHEMAS.items():
        if key in up:
            return cfg
    if "BLENDER" in up or "VFX" in up or "ANIMATION" in up:
        return _DEFAULT_SCHEMAS["VFX & 3D"]
    if "CAPTION" in up or "SUBTITLE" in up or "TRANSCRIPT" in up:
        return _DEFAULT_SCHEMAS["SUBTITLES & CAPTIONS"]
    if "AUDIO" in up or "VOICE" in up or "MUSIC" in up or "SOUND" in up:
        return _DEFAULT_SCHEMAS["AUDIO & VOICE"]
    if "COLOR" in up or "GRADING" in up or "COLOUR" in up:
        return _DEFAULT_SCHEMAS["COLOR GRADING"]
    if "MOTION" in up or "DESIGN" in up or "UI" in up:
        return _DEFAULT_SCHEMAS["MOTION DESIGN"]
    if "CLIP" in up or "SOCIAL" in up:
        return _DEFAULT_SCHEMAS["CLIPPING & SOCIAL"]
    if "EDIT" in up or "TIMELINE" in up or "CUT" in up:
        return _DEFAULT_SCHEMAS["VIDEO EDITING"]
    return _DEFAULT_SCHEMAS["CORE"]


def enrich_skill_entry(entry: dict[str, Any], root_dir: Path) -> dict[str, Any]:
    """Return a copy of `entry` enriched with full standardized metadata."""
    enriched = dict(entry)
    skill_id = str(enriched.get("id") or "").strip()
    rel_path = str(enriched.get("skill_path") or "").strip()
    category = str(enriched.get("category") or "CORE").strip()

    md_audit: dict[str, Any] = {"safe_doc": True, "warnings": [], "frontmatter": {}}
    if rel_path:
        md_file = (root_dir / rel_path).resolve()
        if md_file.exists():
            md_audit = audit_skill_markdown(md_file)

    fm = md_audit.get("frontmatter") or {}
    defaults = _select_category_defaults(category)
    override = dict(_SKILL_OVERRIDES.get(skill_id, {}))

    if skill_id.startswith("blender-"):
        override.setdefault("execution_method", "blender_headless")
        override.setdefault("dependencies", ["blender-5.3.0", "bpy"])
        override.setdefault("required_permissions", ["filesystem.read", "filesystem.write", "process.blender"])
        override.setdefault("resource_requirements", {"cpu_cores": 4, "ram_gb": 4.0, "vram_gb": 2.0, "gpu_optional": True})

    desc = (
        str(enriched.get("description") or "").strip()
        or str(fm.get("description") or "").strip()
        or str(md_audit.get("summary") or "").strip()
        or f"{_human_title(skill_id)} capability in VersaPyx Studio."
    )
    if len(desc) > 260:
        desc = desc[:257].rstrip() + "..."

    origin = str(enriched.get("origin") or "versapyx")
    version = str(override.get("version") or ("2.0.0" if "2.0" in origin else "1.0.0"))

    enriched["name"] = str(enriched.get("name") or fm.get("name") or _human_title(skill_id))
    enriched["description"] = desc
    enriched["version"] = version
    enriched["entrypoint"] = str(enriched.get("entrypoint") or "engine.orchestration.skill_exec:execute_skill")
    enriched["execution_method"] = str(override.get("execution_method") or defaults["execution_method"])
    enriched["dependencies"] = list(override.get("dependencies") or defaults["dependencies"])
    enriched["required_permissions"] = list(override.get("required_permissions") or defaults["required_permissions"])
    enriched["resource_requirements"] = dict(override.get("resource_requirements") or defaults["resource_requirements"])
    enriched["input_schema"] = dict(override.get("input_schema") or _default_input_schema(skill_id, category))
    enriched["output_schema"] = dict(override.get("output_schema") or _default_output_schema(skill_id))
    enriched["config_options"] = dict(
        override.get("config_options")
        or {"enabled": True, "timeout_sec": 300, "hardware_adaptive": True}
    )
    enriched["safety_status"] = "verified" if md_audit.get("safe_doc", True) else f"flagged:{','.join(md_audit.get('warnings', []))}"
    enriched["enabled"] = bool(enriched.get("enabled", True))
    return enriched
