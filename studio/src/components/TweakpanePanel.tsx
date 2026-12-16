import React, { useEffect, useRef } from "react";
import { Pane } from "tweakpane";

export interface VisualAdjustments {
  bloom: number;
  grain: number;
  vignette: number;
  enable3DVfx: boolean;
  captionScale: number;
  exposureBoost: number;
}

interface TweakpanePanelProps {
  value: VisualAdjustments;
  onChange: (next: VisualAdjustments) => void;
}

export const TweakpanePanel: React.FC<TweakpanePanelProps> = ({ value, onChange }) => {
  const containerRef = useRef<HTMLDivElement | null>(null);
  const paneRef = useRef<Pane | null>(null);
  const stateRef = useRef<VisualAdjustments>({ ...value });
  const onChangeRef = useRef(onChange);
  onChangeRef.current = onChange;

  useEffect(() => {
    Object.assign(stateRef.current, value);
    (paneRef.current as any)?.refresh?.();
  }, [value]);

  useEffect(() => {
    if (!containerRef.current) return;
    const pane = new Pane({ container: containerRef.current, title: "Visual & VFX Inspector (Tweakpane)" });
    paneRef.current = pane;
    const params = stateRef.current;

    const fVfx = pane.addFolder({ title: "Cinematic VFX", expanded: true });
    fVfx.addBinding(params, "enable3DVfx", { label: "Three.Quarks 3D" }).on("change", () =>
      onChangeRef.current({ ...params })
    );
    fVfx.addBinding(params, "bloom", { min: 0, max: 1.2, step: 0.02, label: "Bloom Glow" }).on("change", () =>
      onChangeRef.current({ ...params })
    );
    fVfx.addBinding(params, "grain", { min: 0, max: 0.35, step: 0.01, label: "Film Grain" }).on("change", () =>
      onChangeRef.current({ ...params })
    );
    fVfx.addBinding(params, "vignette", { min: 0, max: 0.6, step: 0.02, label: "Vignette" }).on("change", () =>
      onChangeRef.current({ ...params })
    );

    const fColor = pane.addFolder({ title: "Color & Captions", expanded: true });
    fColor.addBinding(params, "exposureBoost", { min: -0.3, max: 0.3, step: 0.02, label: "Exposure" }).on(
      "change",
      () => onChangeRef.current({ ...params })
    );
    fColor.addBinding(params, "captionScale", { min: 0.75, max: 1.35, step: 0.05, label: "Caption Scale" }).on(
      "change",
      () => onChangeRef.current({ ...params })
    );

    return () => {
      pane.dispose();
      paneRef.current = null;
    };
  }, []);

  return <div ref={containerRef} style={{ width: "100%" }} />;
};
