<script setup lang="ts">
import type { MovieSummary, TVSummary } from '~/types/tmdb'

const props = defineProps<{
  title: string
  path: string
  query?: Record<string, unknown>
  seeAll?: string
  limit?: number
}>()

const { items, pending, error, refresh } = useApiList<MovieSummary | TVSummary>(
  `row:${props.path}:${JSON.stringify(props.query ?? {})}`,
  props.path,
  props.query,
)
const shown = computed(() => items.value.slice(0, props.limit ?? 20))
</script>

<template>
  <section class="mx-auto max-w-7xl px-4 py-5">
    <div class="mb-3 flex items-end justify-between">
      <h2 class="text-xl font-semibold">{{ title }}</h2>
      <NuxtLink v-if="seeAll" :to="seeAll" class="text-sm text-zinc-400 hover:text-crimson-400">See all</NuxtLink>
    </div>
    <ErrorState v-if="error" :message="errorMessage(error)" @retry="refresh()" />
    <div v-else class="-mx-4 flex snap-x gap-4 overflow-x-auto px-4 pb-2 [scrollbar-width:thin]">
      <template v-if="pending && !shown.length">
        <SkeletonCard v-for="n in 8" :key="n" class="w-36 shrink-0 sm:w-40" />
      </template>
      <MovieCard v-for="m in shown" v-else :key="m.id" :item="m" class="w-36 shrink-0 snap-start sm:w-40" />
    </div>
  </section>
</template>
