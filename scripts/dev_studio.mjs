import { spawn } from "node:child_process";
import fs from "node:fs";
import http from "node:http";
import path from "node:path";
import { fileURLToPath } from "node:url";

const ROOT_DIR = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const BACKEND_PORT = Number(process.env.VERSAPYX_PORT || 8420);
const HEALTH_URL = `http://127.0.0.1:${BACKEND_PORT}/api/health`;

function checkHealth() {
  return new Promise((resolve) => {
    const req = http.get(HEALTH_URL, { timeout: 1000 }, (res) => {
      res.resume();
      resolve(res.statusCode === 200);
    });
    req.on("error", () => resolve(false));
    req.on("timeout", () => {
      req.destroy();
      resolve(false);
    });
  });
}

function resolvePython() {
  const candidates =
    process.platform === "win32"
      ? [path.join(ROOT_DIR, ".venv", "Scripts", "python.exe"), "python"]
      : [path.join(ROOT_DIR, ".venv", "bin", "python"), "python3", "python"];
  for (const cand of candidates) {
    if (!path.isAbsolute(cand) || fs.existsSync(cand)) {
      return cand;
    }
  }
  return "python";
}

async function main() {
  let backendProc = null;
  const alreadyRunning = await checkHealth();

  if (!alreadyRunning) {
    const py = resolvePython();
    console.log(`[versapyx] Starting FastAPI backend on http://127.0.0.1:${BACKEND_PORT} ...`);
    backendProc = spawn(
      py,
      ["-m", "uvicorn", "engine.server:app", "--host", "127.0.0.1", "--port", String(BACKEND_PORT), "--log-level", "warning"],
      {
        cwd: ROOT_DIR,
        env: { ...process.env, PYTHONPATH: ROOT_DIR },
        stdio: "inherit",
      }
    );
    backendProc.on("error", (err) => {
      console.error("[versapyx] Failed to start Python backend:", err.message);
    });

    const deadline = Date.now() + 25000;
    while (Date.now() < deadline) {
      if (await checkHealth()) break;
      await new Promise((r) => setTimeout(r, 300));
    }
  }

  const viteBin = path.join(ROOT_DIR, "node_modules", "vite", "bin", "vite.js");
  const viteArgs = [viteBin, "--port", "5173", ...process.argv.slice(2)];
  const viteProc = spawn(process.execPath, viteArgs, {
    cwd: ROOT_DIR,
    stdio: "inherit",
  });

  const cleanup = () => {
    if (backendProc && !backendProc.killed) {
      try {
        backendProc.kill();
      } catch {}
    }
  };

  process.on("SIGINT", () => {
    cleanup();
    process.exit(0);
  });
  process.on("SIGTERM", () => {
    cleanup();
    process.exit(0);
  });
  viteProc.on("exit", (code) => {
    cleanup();
    process.exit(code ?? 0);
  });
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
