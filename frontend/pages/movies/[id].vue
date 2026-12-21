<script setup lang="ts">
import { Star, Clock, Calendar } from 'lucide-vue-next'
import { Play } from 'lucide-vue-next'
import type { Credits, LibraryItem, MovieDetail, MovieSummary, Videos } from '~/types/tmdb'

const api = useApi()
const route = useRoute()
const id = computed(() => Number(route.params.id))
if (!Number.isInteger(id.value) || id.value <= 0) throw createError({ statusCode: 404, statusMessage: 'Movie not found' })

const { data, error, refresh } = await useAsyncData(`movie-${id.value}`, async () => {
  const [detail, credits, videos, free] = await Promise.all([
    api.get<MovieDetail>(`/movies/${id.value}`),
    api.get<Credits>(`/movies/${id.value}/credits`).catch(() => null),
    api.get<Videos>(`/movies/${id.value}/videos`).catch(() => null),
    api.get<LibraryItem>(`/library/by-tmdb/${id.value}`).catch(() => null), // 404 = not in free library
  ])
  return { movie: detail.data, credits: credits?.data ?? null, videos: videos?.data.results ?? [], free: free?.data ?? null }
})

if (error.value && (error.value as { statusCode?: number }).statusCode === 404) {
  throw createError({ statusCode: 404, statusMessage: 'Movie not found', fatal: true })
}

const movie = computed(() => data.value?.movie)
const trailer = computed(() => pickTrailer(data.value?.videos ?? []))
const directors = computed(() => (data.value?.credits?.crew ?? []).filter((c) => c.job === 'Director'))
const writers = computed(() => [...new Map((data.value?.credits?.crew ?? []).filter((c) => c.job === 'Writer' || c.job === 'Screenplay').map((c) => [c.id, c])).values()])
useHead(() => ({ title: movie.value ? `${movie.value.title} — CINEMORA` : 'CINEMORA' }))
</script>

<template>
  <div v-if="movie">
    <section class="relative">
      <div class="absolute inset-0 h-[70vh] min-h-[460px]">
        <TmdbImage :src="backdropUrl(movie.backdrop_path, 'w1280')" :alt="`${movie.title} backdrop`" eager />
        <div class="absolute inset-0 bg-gradient-to-t from-ink-950 via-ink-950/80 to-ink-950/40" />
      </div>
      <div class="relative mx-auto flex max-w-7xl flex-col gap-8 px-4 pb-10 pt-24 md:flex-row md:pt-32">
        <div class="mx-auto aspect-[2/3] w-56 shrink-0 overflow-hidden rounded-xl shadow-2xl ring-1 ring-white/10 md:mx-0 md:w-72">
          <TmdbImage :src="posterUrl(movie.poster_path, 'w500')" :alt="movie.title" eager />
        </div>
        <div class="min-w-0 flex-1">
          <h1 class="text-3xl font-bold md:text-5xl">{{ movie.title }}</h1>
          <p v-if="movie.tagline" class="mt-1 italic text-zinc-400">{{ movie.tagline }}</p>
          <div class="mt-4 flex flex-wrap items-center gap-x-5 gap-y-2 text-sm text-zinc-300">
            <span class="inline-flex items-center gap-1.5"><Star class="h-4 w-4 fill-amber-400 text-amber-400" /><b>{{ formatRating(movie.vote_average) }}</b><span class="text-zinc-500">({{ movie.vote_count.toLocaleString() }} TMDB votes)</span></span>
            <span class="inline-flex items-center gap-1.5"><Calendar class="h-4 w-4 text-zinc-500" />{{ formatDate(movie.release_date) }}</span>
            <span v-if="formatRuntime(movie.runtime)" class="inline-flex items-center gap-1.5"><Clock class="h-4 w-4 text-zinc-500" />{{ formatRuntime(movie.runtime) }}</span>
          </div>
          <div class="mt-4 flex flex-wrap gap-2">
            <NuxtLink v-for="g in movie.genres" :key="g.id" :to="{ path: '/discover', query: { genre: g.id } }" class="rounded-full border border-white/15 px-3 py-1 text-xs hover:border-crimson-500">{{ g.name }}</NuxtLink>
          </div>
          <NuxtLink v-if="data?.free" :to="`/watch/${data.free.slug}`" class="mt-5 inline-flex items-center gap-2 rounded-md bg-crimson-600 px-5 py-2.5 text-sm font-semibold transition hover:bg-crimson-500">
            <Play class="h-4 w-4 fill-white" /> Watch free
          </NuxtLink>
          <h2 class="mt-6 text-lg font-semibold">Overview</h2>
          <p class="mt-1 max-w-3xl leading-relaxed text-zinc-300">{{ movie.overview || 'No overview available.' }}</p>
          <dl class="mt-5 grid max-w-3xl grid-cols-1 gap-3 text-sm sm:grid-cols-2">
            <div v-if="directors.length"><dt class="text-zinc-500">Director</dt><dd>{{ directors.map((d) => d.name).join(', ') }}</dd></div>
            <div v-if="writers.length"><dt class="text-zinc-500">Writers</dt><dd>{{ writers.map((d) => d.name).join(', ') }}</dd></div>
          </dl>
        </div>
      </div>
    </section>

    <WhereToWatch :movie-id="movie.id" />

    <section v-if="data?.credits?.cast.length" class="mx-auto max-w-7xl px-4 py-6">
      <h2 class="mb-4 text-xl font-semibold">Cast</h2>
      <div class="-mx-4 flex gap-4 overflow-x-auto px-4 pb-2 [scrollbar-width:thin]">
        <PersonCard v-for="c in data.credits.cast" :key="c.id" :name="c.name" :role="c.character" :profile="c.profile_path" />
      </div>
    </section>

    <section v-if="trailer" class="mx-auto max-w-4xl px-4 py-6">
      <h2 class="mb-4 text-xl font-semibold">Trailer</h2>
      <TrailerEmbed :video-key="trailer.key" :title="movie.title" />
    </section>

    <section v-if="movie.production_companies.length" class="mx-auto max-w-7xl px-4 py-6">
      <h2 class="mb-3 text-xl font-semibold">Production Companies</h2>
      <ul class="flex flex-wrap gap-3">
        <li v-for="c in movie.production_companies" :key="c.id" class="flex items-center gap-2 rounded-lg border border-white/10 bg-ink-800 px-3 py-2 text-sm">
          <img v-if="c.logo_path" :src="logoUrl(c.logo_path, 'w92')!" :alt="c.name" loading="lazy" class="h-6 w-auto rounded bg-white/90 p-0.5" />
          {{ c.name }}
        </li>
      </ul>
    </section>

    <MovieRow title="Recommendations" :path="`/movies/${movie.id}/recommendations`" />
    <MovieRow title="Similar Movies" :path="`/movies/${movie.id}/similar`" />
    <div class="h-8" />
  </div>

  <div v-else class="mx-auto max-w-7xl px-4 py-16">
    <ErrorState :message="errorMessage(error)" @retry="refresh()" />
  </div>
</template>
