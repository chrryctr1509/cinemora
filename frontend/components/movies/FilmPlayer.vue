<script setup lang="ts">
import { computed, ref } from 'vue'

const props = withDefaults(defineProps<{
  kind: 'movie' | 'tv'
  filmId: number
  title: string
  season?: number
  episode?: number
}>(), {
  season: 1,
  episode: 1,
})

const config = useRuntimeConfig()
const server = ref('vidy')
const servers = [
  { value: 'vidy', label: 'Vidy' },
  { value: 'embedmaster', label: 'EmbedMaster' },
  { value: 'vidsrc', label: 'VidSrc' },
  { value: 'vidlink', label: 'VidLink' },
]

const playerUrl = computed(() => {
  const base = String(config.public.apiBase).replace(/\/$/, '')
  const path = props.kind === 'movie'
    ? `/movies/${props.filmId}/player`
    : `/tv/${props.filmId}/player`
  // Kept relative when apiBase is: the server does not know the public host, and the browser keeps its URL.
  const query = new URLSearchParams({ server: server.value })
  if (props.kind === 'tv') {
    query.set('season', String(props.season))
    query.set('episode', String(props.episode))
  }
  return `${base}${path}?${query}`
})
</script>

<template>
  <section class="mx-auto max-w-7xl px-4 py-6">
    <div class="mb-3 flex flex-wrap items-center justify-between gap-3">
      <div>
        <h2 class="text-xl font-semibold">Now Playing</h2>
        <p class="mt-1 text-sm text-zinc-400">
          {{ title }}<template v-if="kind === 'tv'"> · Season {{ season }}, Episode {{ episode }}</template>
        </p>
      </div>
      <label class="flex items-center gap-2 text-sm text-zinc-400">
        Server
        <select v-model="server" class="rounded-lg border border-white/10 bg-ink-800 px-3 py-2 text-white outline-none focus:border-crimson-500">
          <option v-for="item in servers" :key="item.value" :value="item.value">{{ item.label }}</option>
        </select>
      </label>
    </div>
    <!-- Not keyed by server: switching servers does not repeat the ad. -->
    <PrerollGate v-slot="{ adShown }" :key="`${kind}-${filmId}-${season}-${episode}`" :page="kind">
      <div class="aspect-video overflow-hidden rounded-xl bg-black ring-1 ring-white/10">
        <iframe
          :key="playerUrl"
          :src="adShown ? `${playerUrl}&autoplay=true` : playerUrl"
          :title="`${title} player`"
          class="h-full w-full"
          allow="autoplay; fullscreen; picture-in-picture; encrypted-media"
          allowfullscreen
          loading="lazy"
          referrerpolicy="strict-origin-when-cross-origin"
        />
      </div>
    </PrerollGate>
    <p class="mt-2 text-xs leading-relaxed text-zinc-500">
      Player disediakan oleh penyedia pihak ketiga. Ketersediaan video, subtitle, iklan, dan kompatibilitas mengikuti server yang dipilih.
    </p>
    <NuxtLink to="/watch" class="mt-3 inline-flex min-h-11 items-center rounded-md border border-white/15 px-4 text-sm font-semibold transition hover:border-crimson-500">
      Video tidak bisa diputar? Lihat film gratis &amp; legal
    </NuxtLink>
  </section>
</template>
