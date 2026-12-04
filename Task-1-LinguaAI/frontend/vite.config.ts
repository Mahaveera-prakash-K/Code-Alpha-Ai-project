import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      '/api': {
        target: 'http://localhost:5000',
        changeOrigin: true,
      },
    },
  },
  build: {
    outDir: 'dist',
    sourcemap: false,
    minify: 'esbuild',
    rollupOptions: {
      output: {
        manualChunks(id) {
           if (id.includes('node_modules')) {
              if (/node_modules\/(react|react-dom|react-router-dom)\//.test(id)) {
                  return 'vendor';
               }
               if (id.includes('node_modules/axios/')) {
                  return 'http';
               }

               if (id.includes('node_modules/lucide-react/')) {
                  return 'icons';
               }
             }
          }
      },
    },
  },
});
