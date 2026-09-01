import path from "path";
import { fileURLToPath } from "url";
import tailwindcss from "@tailwindcss/vite";
import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";
import { viteSingleFile } from "vite-plugin-singlefile";

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

// https://vite.dev/config/
export default defineConfig(({ command }) => ({
  // vite-plugin-singlefile adjusts build output for a one-file dist bundle.
  // Applying it during `vite dev` can break the dev server; keep it build-only.
  plugins: [react(), tailwindcss(), ...(command === "build" ? [viteSingleFile()] : [])],
  server: {
    proxy: {
      "/api/kr": { target: "http://127.0.0.1:8765", changeOrigin: true },
      "/api/health": { target: "http://127.0.0.1:8765", changeOrigin: true },
      "/api/yahoo": { target: "http://127.0.0.1:8765", changeOrigin: true },
      "/api/predict": { target: "http://127.0.0.1:8765", changeOrigin: true },
      "/api/train": { target: "http://127.0.0.1:8765", changeOrigin: true },
    },
  },
  resolve: {
    alias: {
      "@": path.resolve(__dirname, "src"),
    },
  },
}));
