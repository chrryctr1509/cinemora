<script setup lang="ts">
import { Star, Clock, Calendar } from 'lucide-vue-next'
import type { FilmDetail } from '~/types/film'

/** Top of the movie and TV detail pages. The slot sits between the genres and the overview. */
defineProps<{ film: FilmDetail }>()
</script>

<template>
  <section class="relative overflow-hidden">
    <div class="absolute inset-0 h-[70vh] min-h-[460px]">
      <FilmImage :src="posterUrl(film.poster_path, 'w1280')" :alt="`${film.title} background`" eager />
      <div class="absolute inset-0 bg-gradient-to-t from-ink-950 via-ink-950/80 to-ink-950/40" />
    </div>
    <div class="relative mx-auto flex max-w-7xl flex-col gap-8 px-4 pb-10 pt-24 md:flex-row md:pt-32">
      <div class="mx-auto aspect-[2/3] w-56 shrink-0 overflow-hidden rounded-xl shadow-2xl ring-1 ring-white/10 md:mx-0 md:w-72">
        <FilmImage :src="posterUrl(film.poster_path, 'w500')" :alt="film.title" eager />
      </div>
      <div class="min-w-0 flex-1">
        <h1 class="text-3xl font-bold md:text-5xl">{{ film.title }}</h1>
        <div class="mt-4 flex flex-wrap items-center gap-x-5 gap-y-2 text-sm text-zinc-300">
          <span class="inline-flex items-center gap-1.5"><Star class="h-4 w-4 fill-amber-400 text-amber-400" /><b>{{ formatRating(film.rating) }}</b></span>
          <span class="inline-flex items-center gap-1.5"><Calendar class="h-4 w-4 text-zinc-500" />{{ film.year ?? 'TBA' }}</span>
          <span v-if="formatRuntime(film.runtime)" class="inline-flex items-center gap-1.5"><Clock class="h-4 w-4 text-zinc-500" />{{ formatRuntime(film.runtime) }}</span>
          <span v-if="film.total_seasons">{{ film.total_seasons }} season{{ film.total_seasons > 1 ? 's' : '' }}</span>
        </div>
        <div class="mt-4 flex flex-wrap gap-2">
          <span v-for="g in film.genres" :key="g" class="rounded-full border border-white/15 px-3 py-1 text-xs">{{ g }}</span>
        </div>
        <slot />
        <h2 class="mt-6 text-lg font-semibold">Overview</h2>
        <p class="mt-1 max-w-3xl leading-relaxed text-zinc-300">{{ film.overview || 'No overview available.' }}</p>
      </div>
    </div>
  </section>
</template>
