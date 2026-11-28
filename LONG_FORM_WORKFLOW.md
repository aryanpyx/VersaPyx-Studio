# VersaPyx Studio Long-Form Workflow (10 to 120 Minutes)

## Hierarchical Data Model
VersaPyx Studio organizes long productions as:
`Project -> Acts (3) -> Chapters (~3 min each) -> Scenes -> Shots -> Frames`

All timing uses exact integer ticks (`254,016,000,000` ticks/second) or integer frame offsets (`frame_to_ticks(frame, fps)`) to eliminate cumulative floating-point drift across 120-minute timelines (216,000 frames at 30 FPS).

## 20-Stage Production Pipeline
1. **Media Ingestion & Verification** (`filmcraft ingest`)
2. **Proxy Generation** (960px ultrafast H.264 proxies in `previews/proxies/`)
3. **Scene Boundary Detection** (Histogram / PySceneDetect)
4. **Speech Transcription** (WhisperX / Faster-Whisper chunked by clip)
5. **Speaker Diarization** (Anonymous `Speaker 1 / 2` labels when HF token present)
6. **Visual Scene Description** (Tagging + optional local VLM/OpenCLIP indexing)
7. **Searchable Footage Indexing** (`cache/media_index/media_index.json` + FAISS when installed)
8. **Narrative Planning** (Multi-act brief & tone lock)
9. **Chapter Creation** (`engine/timeline/longform.py`)
10. **Rough-Cut Assembly** (Editorial brain shot ranking)
11. **Fine-Cut Refinement** (J/L cuts, pacing balance)
12. **B-Roll Insertion** (Topic-matched supporting clips)
13. **Narration Generation** (Chapter/sentence chunked TTS with uniform loudness)
14. **Motion Graphics & Titles** (Chapter cards, lower thirds, infographics)
15. **Colour Correction & Matching** (Shot-to-shot matching + sequence LUT)
16. **Sound Design** (Voice cleanup, sidechain music ducking, ambience)
17. **Subtitle Alignment** (Word-timed SRT/VTT/JSON)
18. **Chapter-Level Rendering** (Normalized `1920x1080`, `yuv420p`, `48kHz stereo AAC` segments saved in `checkpoints/<project_id>/`)
19. **Chapter Quality Inspection** (Stream & frame validation per chunk)
20. **Final Assembly & Mastering** (Zero-re-encode FFmpeg stream-copy concat + `+faststart` + 6-pass review)

## Checkpoint & Crash Recovery
After each chapter completes, `checkpoints/<project_id>/checkpoint_state.json` records verified chunk paths. If a 120-minute render is interrupted at any chapter, run:
```powershell
.\filmcraft.cmd resume --project <project_id>
```
Only uncompleted chapters are rendered; validated chunks are reused immediately.
