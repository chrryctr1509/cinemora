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
  // In Docker, /api is proxied to the backend so the browser only needs one origin.
  routeRules: {
    // Needs the login cookie, which only the browser has.
    '/admin': { ssr: false, headers: { 'X-Robots-Tag': 'noindex', 'X-Frame-Options': 'DENY' } },
    ...(process.env.API_PROXY_TARGET
      ? { '/api/**': { proxy: `${process.env.API_PROXY_TARGET}/api/**` } }
      : {}),
  },
  runtimeConfig: {
    public: {
      apiBase: process.env.NUXT_PUBLIC_API_BASE || 'http://localhost:8000/api',
      // True where the proxy asks for a login on anime playback: load the player only on click.
      animePlayerLocked: false,
    },
  },
  app: {
    head: {
      title: 'GEFLIX',
      meta: [{ name: 'description', content: 'Discover movies and TV series with GEFLIX.' }],
      link: [
        { rel: 'icon', href: '/favicon.ico', sizes: '48x48' },
        { rel: 'apple-touch-icon', href: '/apple-touch-icon.png' },
      ],
    },
  },
})
