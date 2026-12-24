<script setup lang="ts">
import type { FilmSummary } from '~/types/film'

const { items, pending, error, refresh } = useApiList<FilmSummary>('tv-list', '/tv/popular')
useHead({ title: 'TV Series — CINEMORA' })
</script>

<template>
  <div class="mx-auto max-w-7xl px-4 py-8">
    <h1 class="text-3xl font-bold">Popular TV Series</h1>
    <MovieGrid class="mt-6" :items="items" :pending="pending" :error="error" empty-title="No series found" @retry="refresh()" />
  </div>
</template>
