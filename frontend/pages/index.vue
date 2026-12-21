<script setup lang="ts">
import type { MovieSummary } from '~/types/tmdb'

const api = useApi()
// Hero = the #1 trending movie today; "Recommended" is seeded from it (real TMDB recommendations).
const { data, error, refresh } = await useAsyncData('home-hero', () => api.get<MovieSummary[]>('/movies/trending', { window: 'day' }))
const hero = computed(() => data.value?.data.find((m) => m.backdrop_path) ?? null)
useHead({ title: 'CINEMORA — Discover movies' })
</script>

<template>
  <div>
    <HeroBanner v-if="hero" :movie="hero" />
    <div v-else-if="error" class="mx-auto max-w-7xl px-4 pt-8"><ErrorState :message="errorMessage(error)" @retry="refresh()" /></div>
    <div v-else class="h-[62vh] min-h-[420px] animate-pulse bg-ink-800" />

    <div class="pb-10 pt-4">
      <WatchRow />
      <MovieRow title="Trending This Week" path="/movies/trending" :query="{ window: 'week' }" />
      <MovieRow title="Popular Movies" path="/movies/popular" see-all="/movies?category=popular" />
      <MovieRow title="Top Rated" path="/movies/top-rated" see-all="/movies?category=top-rated" />
      <MovieRow title="Upcoming" path="/movies/upcoming" see-all="/movies?category=upcoming" />
      <MovieRow v-if="hero" :title="`Recommended: because of ${hero.title}`" :path="`/movies/${hero.id}/recommendations`" />
      <MovieRow title="Popular TV Series" path="/tv/popular" see-all="/tv" />
      <GenreExplorer />
    </div>
  </div>
</template>
