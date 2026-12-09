import { fileURLToPath, URL } from 'node:url'
import { defineConfig, loadEnv } from 'vite'
import vue from '@vitejs/plugin-vue'

export default defineConfig(({ mode }) => {
  // eslint-disable-next-line no-undef
  const env = loadEnv(mode, process.cwd(), '')
  return {
    plugins: [vue()],
    resolve: {
      alias: {
        '@': fileURLToPath(new URL('./src', import.meta.url))
      }
    },
    server: {
      proxy: {
        '^/api': {
          target: env.VITE_API_URL || 'http://api:5050',
          changeOrigin: true,
          ws: true
        }
      },
      watch: {
        ignored: ['**/node_modules/**', '**/dist/**', '**/.git/**'],
        // Windows / Docker 绑卷挂载下 inotify 不可用，改用轮询监听源码变更
        usePolling: true,
        interval: 300,
      },
      host: '0.0.0.0',
    }
  }
})
