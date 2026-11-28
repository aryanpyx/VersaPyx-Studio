---
name: filmcraft-media-analysis
description: Inspects raw images, video clips, logos, and audio files using OpenCV, FFprobe, Pillow, NumPy, and Librosa. Detects resolution, orientation, faces/subjects (privacy-preserving bounding boxes only), scene cuts, camera motion, blur, duplicates, exposure, audio loudness, and key moments.
---

# FilmCraft Media Analysis (`agents/media_intelligence.py`)

## Capabilities
- **Technical Probing**: FFprobe container/codec/FPS/duration/audio streams + EXIF orientation handling for JPG/PNG/WebP.
- **Visual Quality Scoring**:
  - Sharpness via Laplacian variance (flags motion-blurred or out-of-focus clips).
  - Exposure & dynamic range via luminance histograms (underexposed/clipped highlight warnings).
  - Duplicate/near-duplicate detection via perceptual dHash distance.
- **Subject & Face Framing**: OpenCV Haar/DNN bounding boxes for safe smart-reframing (never identifies unknown individuals; used strictly to avoid cropping heads or faces).
- **Motion & Scene Analysis**: Optical flow camera movement classification (`static`, `pan`, `tilt`, `push`, `handheld-shake`) and histogram-based scene boundary detection.
- **Audio Quality**: Peak dBFS, RMS energy, silence ratio, clipping detection.

## Usage
```powershell
.\.venv\Scripts\python.exe -m agents.media_intelligence --scan
```
Outputs a structured JSON manifest in `projects/<project_id>/media_report.json`.
