import React, { useEffect, useMemo } from "react";
import { ThreeCanvas } from "@remotion/three";
import { EffectComposer, Bloom, Vignette } from "@react-three/postprocessing";
import { useCurrentFrame, useVideoConfig } from "remotion";
import * as THREE from "three";
import {
  BatchedRenderer,
  ColorRange,
  ConstantValue,
  IntervalValue,
  ParticleSystem,
  RenderMode,
  SphereEmitter,
  Vector4,
} from "three.quarks";

interface VfxParticlesProps {
  width: number;
  height: number;
  primary: string;
  accent: string;
  styleKind: string;
  bloomIntensity: number;
}

class WebGLErrorBoundary extends React.Component<
  { children: React.ReactNode },
  { hasError: boolean }
> {
  constructor(props: { children: React.ReactNode }) {
    super(props);
    this.state = { hasError: false };
  }
  static getDerivedStateFromError() {
    return { hasError: true };
  }
  render() {
    if (this.state.hasError) return null;
    return this.props.children;
  }
}

function hexToVec4(hex: string, alpha: number): Vector4 {
  const clean = hex.replace("#", "").padEnd(6, "f");
  const r = parseInt(clean.slice(0, 2), 16) / 255;
  const g = parseInt(clean.slice(2, 4), 16) / 255;
  const b = parseInt(clean.slice(4, 6), 16) / 255;
  return new Vector4(r, g, b, alpha);
}

const QuarksScene: React.FC<{ primary: string; accent: string; styleKind: string; bloomIntensity: number }> = ({
  primary,
  accent,
  styleKind,
  bloomIntensity,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const { batchRenderer, system } = useMemo(() => {
    const batch = new BatchedRenderer();
    const mat = new THREE.MeshBasicMaterial({
      color: 0xffffff,
      transparent: true,
      opacity: 0.72,
      blending: THREE.AdditiveBlending,
      depthWrite: false,
    });
    const sys = new ParticleSystem({
      duration: 6,
      looping: true,
      prewarm: true,
      startLife: new IntervalValue(2.0, 4.2),
      startSpeed: new IntervalValue(styleKind === "sparks" ? 1.4 : 0.35, styleKind === "sparks" ? 2.6 : 0.9),
      startSize: new IntervalValue(0.05, 0.14),
      startColor: new ColorRange(hexToVec4(primary, 0.65), hexToVec4(accent, 0.45)),
      worldSpace: true,
      emissionOverTime: new ConstantValue(styleKind === "sparks" ? 18 : 10),
      shape: new SphereEmitter({ radius: 5.5, thickness: 1 }),
      material: mat,
      renderMode: RenderMode.BillBoard,
      renderOrder: 2,
    });
    sys.emitter.position.set(0, -1.2, 0);
    batch.addSystem(sys);
    return { batchRenderer: batch, system: sys };
  }, [primary, accent, styleKind]);

  useEffect(() => {
    return () => {
      batchRenderer.deleteSystem(system);
      system.dispose();
    };
  }, [batchRenderer, system]);

  // Deterministic frame-step update for Remotion seek safety
  useMemo(() => {
    const dt = 1 / Math.max(24, fps);
    system.restart();
    const steps = Math.min(90, Math.max(1, frame % 90));
    for (let i = 0; i < steps; i++) {
      batchRenderer.update(dt);
    }
  }, [frame, fps, batchRenderer, system]);

  return (
    <>
      <primitive object={batchRenderer} />
      <primitive object={system.emitter} />
      <EffectComposer multisampling={0}>
        <Bloom intensity={Math.max(0.1, bloomIntensity)} luminanceThreshold={0.25} mipmapBlur />
        <Vignette eskil={false} offset={0.22} darkness={0.45} />
      </EffectComposer>
    </>
  );
};

export const VfxParticles: React.FC<VfxParticlesProps> = ({
  width,
  height,
  primary,
  accent,
  styleKind,
  bloomIntensity,
}) => {
  return (
    <WebGLErrorBoundary>
      <div style={{ position: "absolute", inset: 0, pointerEvents: "none", zIndex: 18 }}>
        <ThreeCanvas
          width={width}
          height={height}
          gl={{ alpha: true, antialias: true, powerPreference: "high-performance" }}
          camera={{ position: [0, 0, 8], fov: 45 }}
          style={{ width: "100%", height: "100%", background: "transparent" }}
        >
          <QuarksScene primary={primary} accent={accent} styleKind={styleKind} bloomIntensity={bloomIntensity} />
        </ThreeCanvas>
      </div>
    </WebGLErrorBoundary>
  );
};
