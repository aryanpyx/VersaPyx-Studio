import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import * as THREE from "three";
import { BatchedRenderer, ParticleSystem, SphereEmitter } from "three.quarks";
import gsap from "gsap";
import { Pane } from "tweakpane";
import { chromium } from "playwright";
import lottie from "lottie-web";
import * as PIXI from "pixi.js";
import { animate } from "motion";

async function main() {
  // 1. Verify Three.js & Three.Quarks instantiation
  const batch = new BatchedRenderer();
  const sys = new ParticleSystem({
    duration: 1,
    looping: true,
    shape: new SphereEmitter({ radius: 2 }),
    material: new THREE.MeshBasicMaterial(),
  });
  batch.addSystem(sys);
  batch.update(0.016);
  assert.ok(batch);

  // 2. Verify GSAP, Tweakpane, Lottie Web, PixiJS, Motion exports
  assert.equal(typeof gsap.to, "function");
  assert.equal(typeof Pane, "function");
  assert.ok(lottie !== undefined && fs.existsSync(path.resolve("node_modules/lottie-web/build/player/lottie.min.js")));
  assert.equal(typeof PIXI.Application, "function");
  assert.equal(typeof animate, "function");

  // 3. Verify Remotion entry files exist
  assert.ok(fs.existsSync(path.resolve("compositions/index.ts")));
  assert.ok(fs.existsSync(path.resolve("compositions/FilmCraftMaster.tsx")));

  // 4. Verify Playwright Chromium launches cleanly
  const browser = await chromium.launch({ headless: true });
  const page = await browser.newPage();
  await page.setContent("<h1>FilmCraft Chromium Smoke OK</h1>");
  const text = await page.textContent("h1");
  assert.equal(text, "FilmCraft Chromium Smoke OK");
  await browser.close();

  console.log("NODE SMOKE TESTS PASSED: Three.js, Three.Quarks, GSAP, Tweakpane, Remotion, Playwright Chromium");
}

main().catch((e) => {
  console.error(e);
  process.exit(1);
});
