import React from "react";
import { Img, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { MotionOverlaySpec, resolveMediaSrc } from "./types";

interface MotionOverlaysProps {
  overlay: MotionOverlaySpec;
  palette: Record<string, string>;
  typography: Record<string, unknown>;
  durationFrames: number;
  brandName: string;
  logoPath?: string | null;
  assetBaseUrl?: string;
  aspectRatio: string;
}

export const MotionOverlays: React.FC<MotionOverlaysProps> = ({
  overlay,
  palette,
  typography,
  durationFrames,
  brandName,
  logoPath,
  assetBaseUrl,
  aspectRatio,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const primary = palette.primary || "#FF5E1A";
  const accent = palette.accent || "#FFD60A";
  const textPrimary = palette.textPrimary || "#F8FAFC";
  const textMuted = palette.textMuted || "#94A3B8";
  const headingFont = String(typography.headingFont || "Inter, system-ui, sans-serif");
  const bodyFont = String(typography.bodyFont || "Inter, system-ui, sans-serif");
  const isVertical = aspectRatio === "9:16";
  const isSquare = aspectRatio === "1:1";

  const springConfig = overlay.curve?.spring || { damping: 18, stiffness: 220, mass: 0.9 };
  const enter = spring({ frame, fps, config: springConfig });
  const exit = interpolate(frame, [Math.max(0, durationFrames - 10), durationFrames], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  // 1. Outro Brand / Logo Reveal Lockup
  if (overlay.role === "outro") {
    const logoSrc = resolveMediaSrc(logoPath, assetBaseUrl);
    const logoScale = spring({ frame, fps, config: { damping: 14, stiffness: 180, mass: 0.8 } });
    const glowPulse = interpolate(Math.sin(frame * 0.14), [-1, 1], [0.35, 0.75]);
    const letterSpacing = interpolate(enter, [0, 1], [0.24, 0.08]);

    return (
      <div
        style={{
          position: "absolute",
          inset: 0,
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          justifyContent: "center",
          background: `radial-gradient(circle at 50% 45%, ${primary}28 0%, rgba(5,7,12,0.92) 68%)`,
          opacity: exit,
          zIndex: 30,
        }}
      >
        <div
          style={{
            position: "absolute",
            width: isVertical ? 380 : 480,
            height: isVertical ? 380 : 480,
            borderRadius: "50%",
            background: `radial-gradient(circle, ${primary}44 0%, transparent 70%)`,
            opacity: glowPulse,
            filter: "blur(32px)",
          }}
        />
        {logoSrc ? (
          <Img
            src={logoSrc}
            style={{
              maxWidth: isVertical ? "56%" : "34%",
              maxHeight: isVertical ? "28%" : "34%",
              objectFit: "contain",
              transform: `scale(${interpolate(logoScale, [0, 1], [0.76, 1])})`,
              filter: `drop-shadow(0 12px 36px ${primary}66)`,
              marginBottom: 24,
            }}
          />
        ) : (
          <div
            style={{
              width: isVertical ? 110 : 128,
              height: isVertical ? 110 : 128,
              borderRadius: 28,
              border: `2px solid ${accent}`,
              background: `linear-gradient(135deg, ${primary}dd, ${palette.secondary || "#38BDF8"}cc)`,
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              transform: `scale(${interpolate(logoScale, [0, 1], [0.72, 1])})`,
              boxShadow: `0 20px 60px ${primary}55`,
              marginBottom: 24,
            }}
          >
            <span
              style={{
                fontFamily: headingFont,
                fontSize: 48,
                fontWeight: 900,
                color: "#FFFFFF",
              }}
            >
              {(brandName || "FC").slice(0, 2).toUpperCase()}
            </span>
          </div>
        )}

        <div style={{ overflow: "hidden" }}>
          <div
            style={{
              fontFamily: headingFont,
              fontSize: isVertical ? 54 : isSquare ? 58 : 72,
              fontWeight: 800,
              letterSpacing: `${letterSpacing}em`,
              color: textPrimary,
              textTransform: "uppercase",
              transform: `translateY(${interpolate(enter, [0, 1], [48, 0])}px)`,
            }}
          >
            {overlay.title || brandName}
          </div>
        </div>
        {overlay.subtitle && (
          <div
            style={{
              fontFamily: bodyFont,
              fontSize: isVertical ? 22 : 24,
              fontWeight: 500,
              color: textMuted,
              marginTop: 12,
              opacity: interpolate(enter, [0.35, 1], [0, 1], { extrapolateLeft: "clamp" }),
            }}
          >
            {overlay.subtitle}
          </div>
        )}
      </div>
    );
  }

  // 2. Kinetic Headline with Masked Staggered Words
  const titleWords = (overlay.title || "").split(/\s+/).filter(Boolean);
  const hasTitle = titleWords.length > 0;
  const hasLowerThird = Boolean(overlay.lowerThirdTitle);
  const safeMargin = Number(overlay.safeMarginPct || 7);

  return (
    <div style={{ position: "absolute", inset: 0, pointerEvents: "none", opacity: exit, zIndex: 25 }}>
      {hasTitle && (
        <div
          style={{
            position: "absolute",
            left: `${safeMargin}%`,
            right: `${safeMargin}%`,
            top: overlay.role === "hook" ? "38%" : "11%",
            transform: overlay.role === "hook" ? "translateY(-50%)" : "none",
            display: "flex",
            flexDirection: "column",
            alignItems: overlay.role === "hook" ? "center" : "flex-start",
          }}
        >
          {overlay.subtitle && (
            <div
              style={{
                fontFamily: bodyFont,
                fontSize: isVertical ? 19 : 18,
                fontWeight: 700,
                letterSpacing: "0.14em",
                textTransform: "uppercase",
                color: accent,
                marginBottom: 10,
                padding: "4px 12px",
                borderRadius: 999,
                background: "rgba(9,13,22,0.68)",
                border: `1px solid ${accent}55`,
                opacity: enter,
              }}
            >
              {overlay.subtitle}
            </div>
          )}
          <div
            style={{
              display: "flex",
              flexWrap: "wrap",
              justifyContent: overlay.role === "hook" ? "center" : "flex-start",
              gap: "8px 16px",
            }}
          >
            {titleWords.map((word, idx) => {
              const wordSpring = spring({
                frame: Math.max(0, frame - idx * (overlay.staggerFrames || 3)),
                fps,
                config: springConfig,
              });
              const ty = interpolate(wordSpring, [0, 1], [54, 0]);
              return (
                <div key={`${word}-${idx}`} style={{ overflow: "hidden", paddingBottom: 4 }}>
                  <div
                    style={{
                      fontFamily: headingFont,
                      fontSize: overlay.role === "hook" ? (isVertical ? 56 : 74) : isVertical ? 40 : 48,
                      fontWeight: Number(typography.headingWeight || 800),
                      letterSpacing: `${Number(typography.trackingEm ?? -0.04)}em`,
                      lineHeight: 1.04,
                      color: idx === titleWords.length - 1 && titleWords.length > 1 ? accent : textPrimary,
                      textShadow: "0 8px 32px rgba(0,0,0,0.65)",
                      transform: `translateY(${ty}px)`,
                    }}
                  >
                    {word}
                  </div>
                </div>
              );
            })}
          </div>
          <div
            style={{
              height: 4,
              width: `${interpolate(enter, [0, 1], [0, overlay.role === "hook" ? 140 : 96])}px`,
              background: `linear-gradient(90deg, ${primary}, ${accent})`,
              borderRadius: 99,
              marginTop: 14,
            }}
          />
        </div>
      )}

      {/* 3. Architectural Lower Third */}
      {hasLowerThird && (
        <div
          style={{
            position: "absolute",
            left: `${safeMargin}%`,
            bottom: isVertical ? "22%" : "8%",
            display: "flex",
            alignItems: "stretch",
            gap: 14,
            transform: `translateX(${interpolate(enter, [0, 1], [-40, 0])}px)`,
            opacity: enter,
          }}
        >
          <div
            style={{
              width: 5,
              borderRadius: 99,
              background: `linear-gradient(180deg, ${primary}, ${accent})`,
              transform: `scaleY(${enter})`,
              transformOrigin: "bottom",
            }}
          />
          <div
            style={{
              background: "rgba(10, 12, 18, 0.78)",
              backdropFilter: "blur(12px)",
              border: "1px solid rgba(255,255,255,0.12)",
              borderRadius: 10,
              padding: "10px 18px",
              boxShadow: "0 12px 32px rgba(0,0,0,0.45)",
            }}
          >
            <div
              style={{
                fontFamily: headingFont,
                fontSize: isVertical ? 22 : 24,
                fontWeight: 700,
                color: textPrimary,
                letterSpacing: "-0.02em",
              }}
            >
              {overlay.lowerThirdTitle}
            </div>
            {overlay.lowerThirdSubtitle && (
              <div
                style={{
                  fontFamily: bodyFont,
                  fontSize: isVertical ? 15 : 16,
                  fontWeight: 500,
                  color: accent,
                  marginTop: 2,
                }}
              >
                {overlay.lowerThirdSubtitle}
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
};
