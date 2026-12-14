import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import path from "node:path";

export default defineConfig({
  plugins: [react()],
  optimizeDeps: {
    entries: ["index.html", "studio/src/main.tsx"],
  },
  resolve: {
    alias: {
      "@": path.resolve(import.meta.dirname, "studio/src"),
      "@compositions": path.resolve(import.meta.dirname, "compositions"),
    },
  },
  server: {
    host: "127.0.0.1",
    port: 5173,
    watch: {
      ignored: [
        "**/.venv/**",
        "**/tools/**",
        "**/integrations/repos/**",
        "**/models/**",
        "**/Raw Clips/**",
        "**/Raw Images/**",
        "**/inputs/**",
        "**/outputs/**",
        "**/projects/**",
        "**/previews/**",
        "**/proxies/**",
        "**/renders/**",
        "**/checkpoints/**",
        "**/logs/**",
        "**/cache/**",
        "**/.agents/**",
      ],
    },
    proxy: {
      "/api": "http://127.0.0.1:8420",
      "/files": "http://127.0.0.1:8420",
      "/framecap": "http://127.0.0.1:8420",
      "/ws": {
        target: "ws://127.0.0.1:8420",
        ws: true,
      },
    },
  },
});
