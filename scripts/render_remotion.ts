import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import { pathToFileURL } from "node:url";
import { bundle } from "@remotion/bundler";
import { renderMedia, selectComposition } from "@remotion/renderer";

function parseArg(flag: string, fallback?: string): string | undefined {
  const idx = process.argv.indexOf(flag);
  if (idx !== -1 && idx + 1 < process.argv.length) return process.argv[idx + 1];
  return fallback;
}

const MIME: Record<string, string> = {
  ".mp4": "video/mp4",
  ".mov": "video/quicktime",
  ".webm": "video/webm",
  ".png": "image/png",
  ".jpg": "image/jpeg",
  ".jpeg": "image/jpeg",
  ".webp": "image/webp",
  ".svg": "image/svg+xml",
  ".wav": "audio/wav",
  ".mp3": "audio/mpeg",
  ".aac": "audio/aac",
};

function startLocalAssetServer(): Promise<{ server: http.Server; baseUrl: string }> {
  return new Promise((resolve) => {
    const server = http.createServer((req, res) => {
      const reqUrl = new URL(req.url || "/", "http://127.0.0.1");
      if (reqUrl.pathname !== "/file") {
        res.statusCode = 404;
        res.end("Not found");
        return;
      }
      const target = reqUrl.searchParams.get("path");
      if (!target || !fs.existsSync(target)) {
        res.statusCode = 404;
        res.end("Missing asset");
        return;
      }
      const stat = fs.statSync(target);
      const ext = path.extname(target).toLowerCase();
      const mime = MIME[ext] || "application/octet-stream";
      const range = req.headers.range;
      res.setHeader("Access-Control-Allow-Origin", "*");
      res.setHeader("Accept-Ranges", "bytes");
      res.setHeader("Content-Type", mime);
      if (range) {
        const parts = range.replace(/bytes=/, "").split("-");
        const start = parseInt(parts[0], 10);
        const end = parts[1] ? parseInt(parts[1], 10) : stat.size - 1;
        res.statusCode = 206;
        res.setHeader("Content-Range", `bytes ${start}-${end}/${stat.size}`);
        res.setHeader("Content-Length", end - start + 1);
        fs.createReadStream(target, { start, end }).pipe(res);
      } else {
        res.setHeader("Content-Length", stat.size);
        fs.createReadStream(target).pipe(res);
      }
    });
    server.listen(0, "127.0.0.1", () => {
      const addr = server.address();
      const port = typeof addr === "object" && addr ? addr.port : 0;
      resolve({ server, baseUrl: `http://127.0.0.1:${port}` });
    });
  });
}

async function main() {
  const propsFile = parseArg("--props");
  const outFile = parseArg("--out") || path.resolve("outputs/remotion_out.mp4");
  const compId = parseArg("--comp", "FilmCraftMaster") || "FilmCraftMaster";
  const concurrency = Math.max(1, parseInt(parseArg("--concurrency", "2") || "2", 10));

  if (!propsFile || !fs.existsSync(propsFile)) {
    throw new Error(`Missing --props file: ${propsFile}`);
  }

  const inputProps = JSON.parse(fs.readFileSync(propsFile, "utf-8"));
  const { server, baseUrl } = await startLocalAssetServer();
  inputProps.assetBaseUrl = baseUrl;

  try {
    const entry = path.resolve("compositions/index.ts");
    const bundleLocation = await bundle({
      entryPoint: entry,
      onProgress: (p) => process.stdout.write(`\rBundling Remotion: ${p}%`),
    });
    process.stdout.write("\n");

    const composition = await selectComposition({
      serveUrl: bundleLocation,
      id: compId,
      inputProps,
    });

    fs.mkdirSync(path.dirname(outFile), { recursive: true });
    await renderMedia({
      composition,
      serveUrl: bundleLocation,
      codec: "h264",
      outputLocation: outFile,
      inputProps,
      concurrency,
      chromiumOptions: {
        gl: "angle",
      },
      onProgress: ({ progress }) => {
        process.stdout.write(`\rRendering Remotion frames: ${Math.round(progress * 100)}%`);
      },
    });
    process.stdout.write(`\nRendered Remotion video: ${outFile}\n`);
  } finally {
    server.close();
  }
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
