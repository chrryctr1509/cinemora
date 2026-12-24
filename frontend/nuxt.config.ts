// The browser only ever talks to our FastAPI backend; the film API key never reaches the client.
export default defineNuxtConfig({
  compatibilityDate: '2024-11-01',
  devtools: { enabled: false },
  modules: ['@nuxtjs/tailwindcss', '@pinia/nuxt', '@vueuse/nuxt'],
  css: ['~/assets/css/main.css'],
  components: [{ path: '~/components', pathPrefix: false }],
  typescript: { strict: true },
  // Dev server is reached through the Apache vhost, so its hostname must be allowed.
  vite: { server: { allowedHosts: ['cinemora.test', 'www.cinemora.test'] } },
  runtimeConfig: {
    public: {
      apiBase: process.env.NUXT_PUBLIC_API_BASE || 'http://localhost:8000/api',
    },
  },
  app: {
    head: {
      title: 'CINEMORA',
      meta: [{ name: 'description', content: 'Discover movies and TV series with CINEMORA.' }],
    },
  },
})
