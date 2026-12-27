<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'

const props = defineProps<{
  slug: string
  title: string
  episode: string
}>()

const config = useRuntimeConfig()
const api = useApi()
const server = ref(1)
// Without this, the browser would show a login prompt to every visitor of the page.
const started = ref(!config.public.animePlayerLocked)
// The number of servers differs per episode; server 1 is the only one always there.
const serverCount = ref(1)
onMounted(async () => {
  try {
    const res = await api.get<{ total: number }>(`/anime/episodes/${encodeURIComponent(props.slug)}/servers`)
    serverCount.value = Math.max(1, res.data.total)
  } catch {
    // Keep server 1: the player itself does not depend on this count.
  }
})
const playerUrl = computed(() => {
  const base = String(config.public.apiBase).replace(/\/$/, '')
  // Kept relative when apiBase is: the server does not know the public host, and the browser keeps its URL.
  return `${base}/anime/episodes/${encodeURIComponent(props.slug)}/player?server=${server.value}`
})
</script>

<template>
  <section class="w-full">
    <div class="mb-3 flex flex-wrap items-center justify-between gap-3">
      <div class="min-w-0">
        <h2 class="text-xl font-semibold">Now Playing</h2>
        <p class="mt-1 truncate text-sm text-zinc-400">{{ title }} · Episode {{ episode }}</p>
      </div>
      <label v-if="serverCount > 1" class="flex items-center gap-2 text-sm text-zinc-400">
        Server
        <select
          v-model.number="server"
          class="rounded-lg border border-white/10 bg-ink-800 px-3 py-2 text-white outline-none focus:border-crimson-500"
          aria-label="Select anime player server"
        >
          <option v-for="n in serverCount" :key="n" :value="n">Server {{ n }}</option>
        </select>
      </label>
    </div>

    <PrerollGate page="anime">
      <div class="aspect-video overflow-hidden rounded-xl bg-black ring-1 ring-white/10">
        <button
          v-if="!started"
          type="button"
          class="flex h-full w-full flex-col items-center justify-center gap-2 text-white transition hover:bg-white/5"
          @click="started = true"
        >
          <span class="rounded-md bg-crimson-600 px-6 py-3 font-semibold">▶ Putar episode {{ episode }}</span>
          <span class="text-xs text-zinc-400">Khusus pemilik situs, perlu login</span>
        </button>
        <iframe
          v-else
          :key="playerUrl"
          :src="playerUrl"
          :title="`${title} episode ${episode} player`"
          class="h-full w-full"
          allow="autoplay; fullscreen; picture-in-picture; encrypted-media"
          allowfullscreen
          sandbox="allow-scripts allow-same-origin allow-forms allow-presentation allow-popups"
          loading="lazy"
          referrerpolicy="strict-origin-when-cross-origin"
        />
      </div>
    </PrerollGate>
    <p class="mt-2 text-xs leading-relaxed text-zinc-500">
      Player disediakan oleh layanan pihak ketiga. Ketersediaan video dan subtitle mengikuti server yang dipilih.
    </p>
  </section>
</template>
