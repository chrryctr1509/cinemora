<script setup lang="ts">
import { Star, Calendar } from 'lucide-vue-next'
import type { Credits, TVDetail, Videos } from '~/types/tmdb'

const api = useApi()
const route = useRoute()
const id = computed(() => Number(route.params.id))
if (!Number.isInteger(id.value) || id.value <= 0) throw createError({ statusCode: 404, statusMessage: 'Series not found' })

const { data, error, refresh } = await useAsyncData(`tv-${id.value}`, async () => {
  const [detail, credits, videos] = await Promise.all([
    api.get<TVDetail>(`/tv/${id.value}`),
    api.get<Credits>(`/tv/${id.value}/credits`).catch(() => null),
    api.get<Videos>(`/tv/${id.value}/videos`).catch(() => null),
  ])
  return { show: detail.data, credits: credits?.data ?? null, videos: videos?.data.results ?? [] }
})

if (error.value && (error.value as { statusCode?: number }).statusCode === 404) {
  throw createError({ statusCode: 404, statusMessage: 'Series not found', fatal: true })
}
const show = computed(() => data.value?.show)
const trailer = computed(() => pickTrailer(data.value?.videos ?? []))
useHead(() => ({ title: show.value ? `${show.value.name} — CINEMORA` : 'CINEMORA' }))
</script>

<template>
  <div v-if="show">
    <section class="relative">
      <div class="absolute inset-0 h-[70vh] min-h-[460px]">
        <TmdbImage :src="backdropUrl(show.backdrop_path, 'w1280')" :alt="`${show.name} backdrop`" eager />
        <div class="absolute inset-0 bg-gradient-to-t from-ink-950 via-ink-950/80 to-ink-950/40" />
      </div>
      <div class="relative mx-auto flex max-w-7xl flex-col gap-8 px-4 pb-10 pt-24 md:flex-row md:pt-32">
        <div class="mx-auto aspect-[2/3] w-56 shrink-0 overflow-hidden rounded-xl shadow-2xl ring-1 ring-white/10 md:mx-0 md:w-72">
          <TmdbImage :src="posterUrl(show.poster_path, 'w500')" :alt="show.name" eager />
        </div>
        <div class="min-w-0 flex-1">
          <h1 class="text-3xl font-bold md:text-5xl">{{ show.name }}</h1>
          <p v-if="show.tagline" class="mt-1 italic text-zinc-400">{{ show.tagline }}</p>
          <div class="mt-4 flex flex-wrap items-center gap-x-5 gap-y-2 text-sm text-zinc-300">
            <span class="inline-flex items-center gap-1.5"><Star class="h-4 w-4 fill-amber-400 text-amber-400" /><b>{{ formatRating(show.vote_average) }}</b></span>
            <span class="inline-flex items-center gap-1.5"><Calendar class="h-4 w-4 text-zinc-500" />{{ formatDate(show.first_air_date) }}</span>
            <span v-if="show.number_of_seasons">{{ show.number_of_seasons }} season{{ show.number_of_seasons > 1 ? 's' : '' }} · {{ show.number_of_episodes }} episodes</span>
          </div>
          <div class="mt-4 flex flex-wrap gap-2">
            <span v-for="g in show.genres" :key="g.id" class="rounded-full border border-white/15 px-3 py-1 text-xs">{{ g.name }}</span>
          </div>
          <h2 class="mt-6 text-lg font-semibold">Overview</h2>
          <p class="mt-1 max-w-3xl leading-relaxed text-zinc-300">{{ show.overview || 'No overview available.' }}</p>
        </div>
      </div>
    </section>
    <section v-if="data?.credits?.cast.length" class="mx-auto max-w-7xl px-4 py-6">
      <h2 class="mb-4 text-xl font-semibold">Cast</h2>
      <div class="-mx-4 flex gap-4 overflow-x-auto px-4 pb-2">
        <PersonCard v-for="c in data.credits.cast.slice(0, 24)" :key="c.id" :name="c.name" :role="c.character" :profile="c.profile_path" />
      </div>
    </section>
    <section v-if="trailer" class="mx-auto max-w-4xl px-4 py-6">
      <h2 class="mb-4 text-xl font-semibold">Trailer</h2>
      <TrailerEmbed :video-key="trailer.key" :title="show.name" />
    </section>
    <div class="h-8" />
  </div>
  <div v-else class="mx-auto max-w-7xl px-4 py-16"><ErrorState :message="errorMessage(error)" @retry="refresh()" /></div>
</template>
