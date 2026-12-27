<script setup lang="ts">
import type { AnimeDetail, AnimeSection } from '~/types/anime'
import type { FilmDetail, FilmSummary } from '~/types/film'

const api = useApi()
const animeHome = () => api.get<AnimeSection[]>('/anime/home').then((r) => r.data)

// Banner = the top titles of each catalog in turn; their details add the overview and rating
// that lists lack. Each detail costs one API request (cached for 12 hours), hence the few slides.
const PER_TYPE = 2
const { data: banner, error, refresh } = await useAsyncData('home-banner', async () => {
  const lists = await Promise.allSettled([
    api.get<FilmSummary[]>('/movies/trending').then((r) => r.data),
    api.get<FilmSummary[]>('/tv/popular').then((r) => r.data),
    animeHome().then((sections) => sections[0]?.items ?? []),
  ])
  const [movies, tv, anime] = lists
  // One failed catalog must not remove the whole banner.
  if (movies.status === 'rejected' && tv.status === 'rejected' && anime.status === 'rejected') throw movies.reason

  const films = (list: PromiseSettledResult<FilmSummary[]>, path: string) =>
    Promise.all((list.status === 'fulfilled' ? list.value : []).filter((f) => f.poster_path).slice(0, PER_TYPE).map((f) =>
      // Nor must one failed detail.
      api.get<FilmDetail>(`${path}/${f.id}`).then((r) => filmSlide(r.data), () => filmSlide(f))))
  const animes = Promise.all((anime.status === 'fulfilled' ? anime.value : []).filter((a) => a.poster_url).slice(0, PER_TYPE).map((a) =>
    api.get<AnimeDetail>(`/anime/titles/${encodeURIComponent(a.slug)}`).then((r) => animeSlide(a, r.data), () => animeSlide(a))))
  const topMovie = movies.status === 'fulfilled' ? movies.value[0] : undefined
  return {
    slides: interleave(...await Promise.all([films(movies, '/movies'), films(tv, '/tv'), animes])),
    topMovie: topMovie && { id: topMovie.id, title: topMovie.title },
  }
})
const topMovie = computed(() => banner.value?.topMovie)

const { data: sections, pending: animePending } = useAsyncData('home-anime', animeHome)
const popularAnime = computed(() => sections.value?.[0]?.items ?? [])
const latestAnime = computed(() => sections.value?.[1]?.items ?? [])
useHead({ title: 'GEFLIX — Discover movies, TV series and anime' })
</script>

<template>
  <div>
    <h1 class="sr-only">GEFLIX</h1>
    <HeroCarousel v-if="banner?.slides.length" :slides="banner.slides" />
    <div v-else-if="error" class="mx-auto max-w-7xl px-4 pt-8"><ErrorState :message="errorMessage(error)" @retry="refresh()" /></div>

    <div class="pb-10 pt-4">
      <MixedRow title="Trending: Movies, TV &amp; Anime" :anime="popularAnime" />
      <AnimeRow title="Popular Anime" :items="popularAnime" :pending="animePending" see-all="/anime" />
      <PageBanner position="middle" />
      <MovieRow title="Popular Movies" path="/movies/popular" see-all="/movies" />
      <MovieRow title="Popular TV Series" path="/tv/popular" see-all="/tv" />
      <AnimeRow title="Latest Anime" :items="latestAnime" :pending="animePending" see-all="/anime?view=latest" />
      <MovieRow title="Trending Movies This Week" path="/movies/trending" see-all="/movies?category=trending" />
      <MovieRow v-if="topMovie" :title="`Recommended: because of ${topMovie.title}`" :path="`/movies/${topMovie.id}/recommendations`" />
      <WatchRow />
    </div>
  </div>
</template>
