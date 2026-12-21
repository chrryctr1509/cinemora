<script setup lang="ts">
import { Star, Info } from 'lucide-vue-next'
import type { MovieSummary } from '~/types/tmdb'

const props = defineProps<{ movie: MovieSummary }>()
const bg = computed(() => backdropUrl(props.movie.backdrop_path, 'w1280'))
</script>

<template>
  <section class="relative h-[62vh] min-h-[420px] w-full overflow-hidden">
    <div class="absolute inset-0"><TmdbImage :src="bg" :alt="movie.title" eager /></div>
    <div class="absolute inset-0 bg-gradient-to-t from-ink-950 via-ink-950/60 to-transparent" />
    <div class="absolute inset-0 bg-gradient-to-r from-ink-950/90 via-ink-950/30 to-transparent" />
    <div class="relative mx-auto flex h-full max-w-7xl flex-col justify-end px-4 pb-12">
      <p class="mb-2 text-xs font-semibold uppercase tracking-[0.3em] text-crimson-400">Featured</p>
      <h1 class="max-w-2xl text-3xl font-bold sm:text-5xl">{{ movie.title }}</h1>
      <div class="mt-3 flex items-center gap-3 text-sm text-zinc-300">
        <span class="inline-flex items-center gap-1"><Star class="h-4 w-4 fill-amber-400 text-amber-400" />{{ formatRating(movie.vote_average) }}</span>
        <span v-if="movie.release_date">{{ formatYear(movie.release_date) }}</span>
      </div>
      <p class="mt-3 line-clamp-3 max-w-xl text-sm text-zinc-300 sm:text-base">{{ movie.overview }}</p>
      <NuxtLink :to="`/movies/${movie.id}`" class="mt-6 inline-flex w-fit items-center gap-2 rounded-md bg-crimson-600 px-5 py-2.5 text-sm font-semibold transition hover:bg-crimson-500">
        <Info class="h-4 w-4" /> View details
      </NuxtLink>
    </div>
  </section>
</template>
