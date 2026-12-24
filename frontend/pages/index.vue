<script setup lang="ts">
import type { FilmDetail, FilmSummary } from '~/types/film'

const api = useApi()
// Hero = the #1 trending movie; its detail adds the overview and rating that lists lack.
const { data: hero, error, refresh } = await useAsyncData('home-hero', async () => {
  const top = (await api.get<FilmSummary[]>('/movies/trending')).data.find((m) => m.poster_path)
  return top ? (await api.get<FilmDetail>(`/movies/${top.id}`)).data : null
})
useHead({ title: 'CINEMORA — Discover movies' })
</script>

<template>
  <div>
    <HeroBanner v-if="hero" :movie="hero" />
    <div v-else-if="error" class="mx-auto max-w-7xl px-4 pt-8"><ErrorState :message="errorMessage(error)" @retry="refresh()" /></div>

    <div class="pb-10 pt-4">
      <WatchRow />
      <MovieRow title="Trending This Week" path="/movies/trending" see-all="/movies?category=trending" />
      <MovieRow title="Popular Movies" path="/movies/popular" see-all="/movies" />
      <MovieRow v-if="hero" :title="`Recommended: because of ${hero.title}`" :path="`/movies/${hero.id}/recommendations`" />
      <MovieRow title="Popular TV Series" path="/tv/popular" see-all="/tv" />
    </div>
  </div>
</template>
