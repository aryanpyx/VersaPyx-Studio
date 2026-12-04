"""Part 5: FilmCraft 2.0 Autonomous Editorial Brain.

Provides configurable 10-factor shot scoring, senior-editor decision rules,
genre-specific pacing priorities, and anti-slop quality constraints.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from engine.models import MediaAssetReport


@dataclass
class ShotScoreWeights:
    narrative_relevance: float = 1.3
    technical_quality: float = 1.0
    subject_clarity: float = 1.2
    composition: float = 0.9
    action_motion: float = 1.0
    audio_usefulness: float = 1.1
    visual_diversity: float = 1.0
    continuity: float = 0.9
    emotional_significance: float = 1.25
    redundancy_penalty: float = 1.4


@dataclass
class ScoredShot:
    asset: MediaAssetReport
    total_score: float
    breakdown: dict[str, float] = field(default_factory=dict)
    recommended_role: str = "broll"  # hook | establishing | interview | action | reaction | broll | climax | closing
    recommended_shot_scale: str = "medium"  # wide | medium | close-up
    hold_priority: bool = False


class AutonomousEditorialBrain:
    """Evaluates raw media with senior-editor judgment rather than pure technical metrics."""

    def __init__(self, weights: ShotScoreWeights | None = None) -> None:
        self.weights = weights or ShotScoreWeights()

    def score_assets(
        self,
        assets: list[MediaAssetReport],
        prompt: str,
        genre: str = "event",
        prioritize_imperfect_moments: bool = True,
    ) -> list[ScoredShot]:
        """Rank all visual assets across 10 editorial dimensions with redundancy control."""
        low_prompt = prompt.lower()
        prompt_terms = {w.strip(",.!?") for w in low_prompt.split() if len(w) > 3}
        scored: list[ScoredShot] = []
        seen_orientations: dict[str, int] = {}

        for idx, asset in enumerate(assets):
            if asset.kind not in {"video", "image"}:
                continue

            fname_low = asset.filename.lower()
            notes_low = " ".join(asset.notes).lower()

            # 1. Narrative relevance (keyword overlap + filename/role cues)
            matches = sum(1 for t in prompt_terms if t in fname_low or t in notes_low)
            rel = min(1.0, 0.45 + 0.18 * matches)

            # 2. Technical quality (with rescue for emotionally/narratively critical moments)
            tech = float(asset.quality_score)
            if prioritize_imperfect_moments and (asset.faces or (asset.has_audio and asset.silence_ratio < 0.55)):
                tech = max(tech, 0.55)

            # 3. Subject clarity (faces or centered gradient saliency)
            clarity = 0.9 if asset.faces else (0.75 if asset.sharpness_score > 60 else 0.5)

            # 4. Composition (non-extreme brightness, non-clipped)
            comp = 0.9 if asset.exposure_status == "balanced" else 0.62

            # 5. Action and motion
            motion = 0.85 if asset.camera_motion in {"pan", "push", "tilt"} else (0.7 if asset.kind == "video" else 0.55)

            # 6. Audio usefulness (for interviews / documentaries)
            audio_u = 0.92 if (asset.has_audio and asset.silence_ratio < 0.6 and asset.audio_peak_db < -0.5) else 0.35

            # 7. Visual diversity
            seen_orientations[asset.orientation] = seen_orientations.get(asset.orientation, 0) + 1
            div = max(0.35, 1.0 - 0.08 * (seen_orientations[asset.orientation] - 1))

            # 8. Continuity & Emotional significance
            emo = 0.9 if asset.faces else (0.8 if asset.key_moments_sec else 0.6)
            cont = 0.8

            # 9. Redundancy penalty
            red_pen = 0.85 if asset.duplicate_of else 0.0

            # Genre tuning (Senior Editor Decision Rules)
            w = self.weights
            genre_bonus = 0.0
            if "interview" in genre or "podcast" in genre or "doc" in genre:
                genre_bonus += audio_u * 0.4
            elif "event" in genre or "aftermovie" in genre or "montage" in genre:
                genre_bonus += motion * 0.35 + emo * 0.25
            elif "ad" in genre or "launch" in genre:
                genre_bonus += tech * 0.35 + comp * 0.25

            total = (
                rel * w.narrative_relevance
                + tech * w.technical_quality
                + clarity * w.subject_clarity
                + comp * w.composition
                + motion * w.action_motion
                + audio_u * w.audio_usefulness
                + div * w.visual_diversity
                + cont * w.continuity
                + emo * w.emotional_significance
                + genre_bonus
                - red_pen * w.redundancy_penalty
            )

            # Classify editorial role & shot scale
            role = "broll"
            scale = "medium"
            if asset.faces and asset.has_audio and asset.silence_ratio < 0.65:
                role = "interview"
                scale = "close-up" if asset.faces[0].w > 0.22 else "medium"
            elif idx == 0 or ("venue" in fname_low or "stage" in fname_low or "wide" in fname_low):
                role = "establishing"
                scale = "wide"
            elif asset.key_moments_sec or asset.camera_motion in {"push", "pan"}:
                role = "action"
                scale = "medium"

            scored.append(
                ScoredShot(
                    asset=asset,
                    total_score=round(total, 3),
                    breakdown={
                        "narrative_relevance": round(rel, 2),
                        "technical_quality": round(tech, 2),
                        "subject_clarity": round(clarity, 2),
                        "composition": round(comp, 2),
                        "action_motion": round(motion, 2),
                        "audio_usefulness": round(audio_u, 2),
                        "visual_diversity": round(div, 2),
                        "emotional_significance": round(emo, 2),
                        "redundancy_penalty": round(red_pen, 2),
                    },
                    recommended_role=role,
                    recommended_shot_scale=scale,
                    hold_priority=(role == "interview" or asset.exposure_status == "balanced" and emo > 0.8),
                )
            )

        scored.sort(key=lambda s: s.total_score, reverse=True)
        return scored

    @staticmethod
    def validate_anti_slop_rules(clips: list[dict[str, Any]]) -> list[str]:
        """Audit planned clips for repetitive zooms, random transitions, or repeated footage."""
        warnings: list[str] = []
        if not clips:
            return warnings
        prev_motion = None
        prev_asset = None
        consecutive_same_motion = 0
        for c in clips:
            m = c.get("camera_motion")
            ap = c.get("asset_path")
            if m == prev_motion:
                consecutive_same_motion += 1
                if consecutive_same_motion >= 2:
                    warnings.append(f"Consecutive identical camera motion '{m}' on {c.get('clip_id')}")
            else:
                consecutive_same_motion = 0
            if ap and ap == prev_asset:
                warnings.append(f"Consecutive repeated asset on {c.get('clip_id')}")
            prev_motion = m
            prev_asset = ap
        return warnings

    @staticmethod
    def validate_promo_unslop_rules(timeline_dict: dict[str, Any]) -> dict[str, Any]:
        """Run HeyDamir Unslop UI/copy/palette audit against product/site promo timelines."""
        from integrations.py.unslop_bridge import audit_promo_timeline

        return audit_promo_timeline(timeline_dict)
