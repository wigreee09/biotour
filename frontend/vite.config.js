import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// Django entrega la página en /app/ y estos archivos en /static/app/ (ver apps/comun/react.py).
export default defineConfig({
  base: "/static/app/",
  plugins: [react()],
});
