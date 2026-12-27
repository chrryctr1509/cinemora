import { fileURLToPath } from 'node:url'
import vue from '@vitejs/plugin-vue'
import { defineConfig } from 'vitest/config'

export default defineConfig({
  plugins: [vue()],
  resolve: { alias: { '~': fileURLToPath(new URL('./', import.meta.url)) } },
  test: { environment: 'happy-dom', environmentOptions: { happyDOM: { settings: { disableIframePageLoading: true } } }, include: ['tests/**/*.test.ts'] },
})
