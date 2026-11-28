---
name: filmcraft-master-director
description: Master orchestrator for FilmCraft autonomous video production. Interprets natural language editing briefs, inspects raw assets, chooses only the needed sub-skills and tools, generates a structured storyboard and timeline, coordinates rendering, and enforces QA before final MP4 delivery.
---

# FilmCraft Master Director

Use this skill whenever the user asks to turn raw media, scripts, logos, or natural-language prompts into a polished video.

## Tool Requirements
- Python `.venv` (`agents/`, `engine/`, `presets/`)
- Node.js (`compositions/`, `remotion`)
- `ffmpeg` & `ffprobe`
- Optional per brief: `whisperx`, `librosa`, `manim`, `blender`, `effectcraft`, `filmcraft-cli.exe`

## Orchestration Workflow
1. **Parse Brief & Select Preset**: Match the user's prompt to one of the 20 presets in `presets/presets.json` via `agents/creative_director.py`. Extract target duration, aspect ratio (`16:9`, `9:16`, `1:1`), FPS (`24`, `30`, `60`), language (`en`, `hi`, `hinglish`), brand logos, and required narrative beats.
2. **Inventory & Analyze Media**: Invoke `filmcraft-media-analysis` across `Raw Clips/`, `Raw Images/`, and `inputs/`. Reject blurry/corrupt/duplicate candidates unless needed.
3. **Plan Narrative & Storyboard**: Invoke `filmcraft-storyboard` to assign clips, B-roll, motion-graphics cards, transitions, and outro logo reveals to a structured timeline.
4. **Audio-First Timing**: Invoke `filmcraft-audio-engine` to select or score music (via Openverse API with verified license or procedural stems), detect beat timestamps with Librosa, and duck music around any voiceover.
5. **Selective Tool Activation**:
   - Invoke `filmcraft-motion-design` + `filmcraft-remotion` for kinetic type, UI callouts, lower thirds, and final compositing.
   - Invoke `filmcraft-cinematic-vfx` only where particles/bloom/grain/3D camera reinforce the story.
   - Invoke `filmcraft-color-grading` to match shots and apply the preset's grade.
   - Invoke `filmcraft-caption-engine` whenever speech/voiceover/narration exists.
6. **Render & Verify**: Execute `engine/pipeline.py` -> `filmcraft-quality-assurance` -> `filmcraft-final-export`. Never claim success without an FFprobe-verified playable output and inspected frames.

## Example
```powershell
.\.venv\Scripts\python.exe -m engine.cli run --prompt "Create a cinematic 45s hackathon aftermovie in 1080p 30fps" --preset hackathon-aftermovie
```
