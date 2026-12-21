<script setup lang="ts">
import type { Genre } from '~/types/tmdb'

const api = useApi()
const { data, error, refresh } = await useAsyncData('genres', () => api.get<Genre[]>('/genres/movie'))
const genres = computed(() => data.value?.data ?? [])
</script>

<template>
  <section class="mx-auto max-w-7xl px-4 py-5">
    <h2 class="mb-3 text-xl font-semibold">Explore by genre</h2>
    <ErrorState v-if="error" :message="errorMessage(error)" @retry="refresh()" />
    <div v-else class="flex flex-wrap gap-2">
      <NuxtLink v-for="g in genres" :key="g.id" :to="{ path: '/discover', query: { genre: g.id } }" class="rounded-full border border-white/10 bg-ink-800 px-4 py-2 text-sm transition hover:border-crimson-500 hover:bg-crimson-700/20">
        {{ g.name }}
      </NuxtLink>
    </div>
  </section>
</template>
