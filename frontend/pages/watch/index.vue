<script setup lang="ts">
import type { LibraryItem } from '~/types/tmdb'

const api = useApi()
const { data, pending, error, refresh } = await useAsyncData('library', () => api.get<LibraryItem[]>('/library'))
const items = computed(() => data.value?.data ?? [])
useHead({ title: 'Free to Watch — CINEMORA' })
</script>

<template>
  <div class="mx-auto max-w-7xl px-4 py-8">
    <h1 class="text-3xl font-bold">Free to Watch</h1>
    <p class="mt-2 max-w-2xl text-sm text-zinc-400">
      Films you can legally watch in full: open movies released under Creative Commons licenses
      and classics in the public domain. For everything else, see “Where to Watch” on each movie page.
    </p>

    <div class="mt-6">
      <ErrorState v-if="error" :message="errorMessage(error)" @retry="refresh()" />
      <div v-else-if="pending && !items.length" class="grid grid-cols-2 gap-4 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 xl:grid-cols-6">
        <SkeletonCard v-for="n in 7" :key="n" />
      </div>
      <EmptyState v-else-if="!items.length" title="The free library is empty" />
      <div v-else class="grid grid-cols-2 gap-4 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 xl:grid-cols-6">
        <WatchCard v-for="i in items" :key="i.slug" :item="i" />
      </div>
    </div>
  </div>
</template>
