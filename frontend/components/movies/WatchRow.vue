<script setup lang="ts">
import type { LibraryItem } from '~/types/film'

const api = useApi()
const { data, pending, error, refresh } = await useAsyncData('home-library', () => api.get<LibraryItem[]>('/library'))
const items = computed(() => data.value?.data ?? [])
</script>

<template>
  <section class="mx-auto max-w-7xl px-4 py-5">
    <div class="mb-3 flex items-end justify-between">
      <div>
        <h2 class="text-xl font-semibold">Watch Free Now</h2>
        <p class="text-xs text-zinc-500">Full movies you can play right here: Creative Commons and public domain.</p>
      </div>
      <NuxtLink to="/watch" class="shrink-0 pl-4 text-sm text-zinc-400 hover:text-crimson-400">See all</NuxtLink>
    </div>
    <ErrorState v-if="error" :message="errorMessage(error)" @retry="refresh()" />
    <ScrollRow v-else label="Watch Free Now">
      <template v-if="pending && !items.length">
        <SkeletonCard v-for="n in 7" :key="n" class="w-36 shrink-0 sm:w-40" />
      </template>
      <WatchCard v-for="i in items" v-else :key="i.slug" :item="i" class="w-36 shrink-0 snap-start sm:w-40" />
    </ScrollRow>
  </section>
</template>
