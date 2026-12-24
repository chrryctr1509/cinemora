<script setup lang="ts">
import type { FilmSummary } from '~/types/film'

const tabs = [{ key: 'popular', label: 'Popular' }, { key: 'trending', label: 'Trending' }] as const
const route = useRoute()
const router = useRouter()
const category = computed(() => tabs.find((t) => t.key === route.query.category)?.key ?? 'popular')

const { items, pending, error, refresh } = useApiList<FilmSummary>('movies-list', () => `/movies/${category.value}`)
useHead({ title: 'Movies — CINEMORA' })
</script>

<template>
  <div class="mx-auto max-w-7xl px-4 py-8">
    <h1 class="text-3xl font-bold">Movies</h1>
    <div class="mt-4 flex flex-wrap gap-2" role="tablist">
      <button v-for="t in tabs" :key="t.key" type="button" role="tab" :aria-selected="category === t.key" class="rounded-full border px-4 py-1.5 text-sm transition" :class="category === t.key ? 'border-crimson-500 bg-crimson-600' : 'border-white/10 hover:border-crimson-500'" @click="router.push({ query: { category: t.key } })">
        {{ t.label }}
      </button>
    </div>
    <MovieGrid class="mt-6" :items="items" :pending="pending" :error="error" empty-title="No movies found" @retry="refresh()" />
  </div>
</template>
