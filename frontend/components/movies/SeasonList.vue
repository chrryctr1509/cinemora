<script setup lang="ts">
import type { Season } from '~/types/film'

const props = defineProps<{ seriesId: number; total: number; title?: string }>()
const api = useApi()
const selected = ref(1)
// Kept apart from the browsed season, so switching season tabs does not interrupt playback.
const playing = ref({ season: 1, episode: 1 })
const isPlaying = (episode: number) => playing.value.season === selected.value && playing.value.episode === episode
const { data, pending, error, refresh } = useAsyncData(
  `seasons-${props.seriesId}`,
  async () => (await api.get<Season>(`/tv/${props.seriesId}/seasons/${selected.value}`)).data,
  { watch: [selected] },
)
</script>

<template>
  <FilmPlayer
    kind="tv"
    :film-id="seriesId"
    :title="title || 'TV Series'"
    :season="playing.season"
    :episode="playing.episode"
  />
  <section class="mx-auto max-w-7xl px-4 py-6">
    <h2 class="mb-3 text-xl font-semibold">Episodes</h2>
    <div class="flex flex-wrap gap-2">
      <button v-for="n in total" :key="n" type="button" :aria-pressed="selected === n" class="rounded-full border px-4 py-1.5 text-sm transition" :class="selected === n ? 'border-crimson-500 bg-crimson-600' : 'border-white/10 hover:border-crimson-500'" @click="selected = n">Season {{ n }}</button>
    </div>
    <div class="mt-4">
      <ErrorState v-if="error" :message="errorMessage(error)" @retry="refresh()" />
      <p v-else-if="pending" class="text-sm text-zinc-500">Loading episodes…</p>
      <p v-else-if="!data?.episodes.length" class="text-sm text-zinc-500">No episodes listed for this season.</p>
      <ol v-else class="grid gap-2 sm:grid-cols-2 lg:grid-cols-3">
        <li v-for="e in data.episodes" :key="e.episode">
          <button type="button" class="flex w-full items-center gap-3 rounded-lg border px-3 py-3 text-left text-sm transition" :class="isPlaying(e.episode) ? 'border-crimson-500 bg-crimson-950/40' : 'border-white/10 bg-ink-800 hover:border-crimson-500/60'" @click="playing = { season: selected, episode: e.episode }">
            <span class="text-zinc-500">{{ e.episode }}</span>
            <span class="min-w-0 flex-1 truncate">{{ e.title || `Episode ${e.episode}` }}</span>
            <span class="text-xs text-crimson-400">{{ isPlaying(e.episode) ? 'Playing' : 'Play' }}</span>
          </button>
        </li>
      </ol>
    </div>
  </section>
</template>
