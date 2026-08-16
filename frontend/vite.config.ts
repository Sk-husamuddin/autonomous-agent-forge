import tailwindcss from '@tailwindcss/vite';
import react from '@vitejs/plugin-react';
import path from 'path';
import { defineConfig } from 'vite';

export default defineConfig(() => {
  return {
    plugins: [react(), tailwindcss()],
    resolve: {
      alias: {
        '@': path.resolve(__dirname, '.'),
      },
    },
    server: {
      port: 5173,
      hmr: process.env.DISABLE_HMR !== 'true',
      watch: process.env.DISABLE_HMR === 'true' ? null : {},
      proxy: {
        '/research': {
          target: 'http://localhost:8001',
          changeOrigin: true,
        },
        '/reports': {
          target: 'http://localhost:8001',
          changeOrigin: true,
        },
        '/health': {
          target: 'http://localhost:8001',
          changeOrigin: true,
        },
      },
    },
  };
});
