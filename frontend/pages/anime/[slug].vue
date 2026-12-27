<script setup lang="ts">
import { ExternalLink, Star } from 'lucide-vue-next'
import type { AnimeDetail } from '~/types/anime'

const api = useApi()
const route = useRoute()
const slug = String(route.params.slug)

const { data, error, refresh } = await useAsyncData(`anime-${slug}`, () =>
  api.get<AnimeDetail>(`/anime/titles/${encodeURIComponent(slug)}`))
if ([404, 422].includes((error.value as { statusCode?: number } | null)?.statusCode ?? 0)) {
  throw createError({ statusCode: 404, statusMessage: 'Anime not found', fatal: true })
}
const anime = computed(() => data.value?.data)
const selectedEpisode = ref<{ episode: string; slug: string } | null>(null)
watch(anime, (value) => {
  if (!value) return
  const firstPlayable = value.episodes.find((episode) => episode.slug)
  selectedEpisode.value = firstPlayable?.slug
    ? { episode: firstPlayable.episode, slug: firstPlayable.slug }
    : null
}, { immediate: true })
const facts = computed(() => {
  const a = anime.value
  if (!a) return []
  return [a.format, a.status, a.season, a.studio, a.duration, a.total_episodes && `${a.total_episodes} episodes`].filter(Boolean)
})
useHead(() => ({ title: anime.value ? `${anime.value.title} — GEFLIX` : 'GEFLIX' }))
</script>

<template>
  <div v-if="anime" class="mx-auto max-w-7xl px-4 py-10">
    <section class="flex flex-col gap-8 md:flex-row">
      <div class="mx-auto aspect-[2/3] w-56 shrink-0 self-start overflow-hidden rounded-xl shadow-2xl ring-1 ring-white/10 md:mx-0 md:w-64">
        <FilmImage :src="anime.poster_url" :alt="anime.title" eager />
      </div>
      <div class="min-w-0 flex-1">
        <h1 class="text-3xl font-bold md:text-5xl">{{ anime.title }}</h1>
        <p v-if="anime.alternative_titles" class="mt-2 text-sm text-zinc-500">{{ anime.alternative_titles }}</p>
        <div class="mt-4 flex flex-wrap items-center gap-x-5 gap-y-2 text-sm text-zinc-300">
          <span class="inline-flex items-center gap-1.5"><Star class="h-4 w-4 fill-amber-400 text-amber-400" /><b>{{ formatRating(anime.rating) }}</b></span>
          <span v-for="(f, i) in facts" :key="i">{{ f }}</span>
        </div>
        <div class="mt-4 flex flex-wrap gap-2">
          <span v-for="g in anime.genres" :key="g" class="rounded-full border border-white/15 px-3 py-1 text-xs">{{ g }}</span>
        </div>
        <h2 class="mt-6 text-lg font-semibold">Find it on official services</h2>
        <div class="mt-2 flex flex-wrap gap-2">
          <a v-for="l in officialAnimeLinks(anime.title)" :key="l.label" :href="l.url" target="_blank" rel="noopener noreferrer" class="inline-flex min-h-11 items-center gap-2 rounded-md border border-white/15 px-4 text-sm font-semibold transition hover:border-crimson-500">
            {{ l.label }} <ExternalLink class="h-4 w-4" />
          </a>
        </div>
        <p class="mt-2 text-xs text-zinc-500">Opens a search for this title. Availability differs per service and region.</p>
        <h2 class="mt-6 text-lg font-semibold">Overview</h2>
        <p class="mt-1 max-w-3xl whitespace-pre-line leading-relaxed text-zinc-300">{{ anime.overview || 'No overview available.' }}</p>
      </div>
    </section>
    <section class="mt-10 space-y-6">
      <AnimePlayer
        v-if="selectedEpisode"
        :key="selectedEpisode.slug"
        :slug="selectedEpisode.slug"
        :title="anime.title"
        :episode="selectedEpisode.episode"
      />
      <PageBanner position="middle" />
      <AnimeSeasons :key="anime.slug" :slug="anime.slug" :title="anime.title" />
      <div>
        <h2 class="mb-3 text-xl font-semibold">Episodes</h2>
        <p v-if="!anime.episodes.length" class="text-sm text-zinc-500">No episodes listed.</p>
        <ol v-else class="grid max-h-[32rem] gap-2 overflow-y-auto sm:grid-cols-2 lg:grid-cols-4">
          <li v-for="(e, i) in anime.episodes" :key="e.slug || `${e.episode}-${i}`">
            <button
              v-if="e.slug"
              type="button"
              class="flex min-h-12 w-full items-center justify-between gap-3 rounded-lg border px-3 py-3 text-left text-sm transition"
              :class="selectedEpisode?.slug === e.slug ? 'border-crimson-500 bg-crimson-600/15' : 'border-white/10 bg-ink-800 hover:border-crimson-500/60'"
              :aria-pressed="selectedEpisode?.slug === e.slug"
              @click="selectedEpisode = { episode: e.episode, slug: e.slug }"
            >
              <span>Episode {{ e.episode }}</span>
              <span class="text-xs text-zinc-500">{{ e.released || 'Play' }}</span>
            </button>
            <div v-else class="flex min-h-12 items-center justify-between gap-3 rounded-lg border border-white/10 bg-ink-800/60 px-3 py-3 text-sm text-zinc-500">
              <span>Episode {{ e.episode }}</span>
              <span class="text-xs">Player unavailable</span>
            </div>
          </li>
        </ol>
      </div>
    </section>
  </div>
  <div v-else class="mx-auto max-w-7xl px-4 py-16"><ErrorState :message="errorMessage(error)" @retry="refresh()" /></div>
</template>
