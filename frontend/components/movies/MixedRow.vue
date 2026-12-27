<script setup lang="ts">
import type { AnimeSummary } from '~/types/anime'
import type { FilmSummary } from '~/types/film'

/** Movies, TV series and anime in turn. A catalog that fails is simply left out. */
const props = defineProps<{ title: string; anime: AnimeSummary[] }>()
const PER_TYPE = 8
const { items: movies, pending: moviesPending } = useApiList<FilmSummary>('mixed:movies', '/movies/trending')
const { items: tv, pending: tvPending } = useApiList<FilmSummary>('mixed:tv', '/tv/popular')
const pending = computed(() => moviesPending.value || tvPending.value)
const cards = computed(() => interleave<{ film?: FilmSummary; anime?: AnimeSummary }>(
  movies.value.slice(0, PER_TYPE).map((film) => ({ film })),
  tv.value.slice(0, PER_TYPE).map((film) => ({ film })),
  props.anime.slice(0, PER_TYPE).map((anime) => ({ anime })),
))
</script>

<template>
  <section v-if="pending || cards.length" class="mx-auto max-w-7xl px-4 py-5">
    <h2 class="mb-3 text-xl font-semibold">{{ title }}</h2>
    <ScrollRow :label="title">
      <template v-if="pending">
        <SkeletonCard v-for="n in 8" :key="n" class="w-36 shrink-0 sm:w-40" />
      </template>
      <template v-for="c in cards" v-else :key="c.film ? `${c.film.type}-${c.film.id}` : c.anime!.slug">
        <MovieCard v-if="c.film" :item="c.film" show-type class="w-36 shrink-0 snap-start sm:w-40" />
        <AnimeCard v-else :item="{ ...c.anime!, format: 'Anime' }" class="w-36 shrink-0 snap-start sm:w-40" />
      </template>
    </ScrollRow>
  </section>
</template>
