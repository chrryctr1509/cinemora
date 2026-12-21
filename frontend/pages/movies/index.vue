<script setup lang="ts">
import type { MovieSummary } from '~/types/tmdb'

const tabs = [
  { key: 'popular', label: 'Popular' },
  { key: 'top-rated', label: 'Top Rated' },
  { key: 'upcoming', label: 'Upcoming' },
  { key: 'now-playing', label: 'Now Playing' },
] as const

const route = useRoute()
const router = useRouter()
const category = computed(() => tabs.find((t) => t.key === route.query.category)?.key ?? 'popular')
const page = computed(() => Math.max(1, Number(route.query.page) || 1))

const { items, meta, pending, error, refresh } = useApiList<MovieSummary>(
  'movies-list', () => `/movies/${category.value}`, () => ({ page: page.value }),
)
const go = (q: Record<string, string | number>) => router.push({ query: { ...route.query, ...q } })
useHead({ title: 'Movies — CINEMORA' })
</script>

<template>
  <div class="mx-auto max-w-7xl px-4 py-8">
    <h1 class="text-3xl font-bold">Movies</h1>
    <div class="mt-4 flex flex-wrap gap-2" role="tablist">
      <button v-for="t in tabs" :key="t.key" type="button" role="tab" :aria-selected="category === t.key" class="rounded-full border px-4 py-1.5 text-sm transition" :class="category === t.key ? 'border-crimson-500 bg-crimson-600' : 'border-white/10 hover:border-crimson-500'" @click="go({ category: t.key, page: 1 })">
        {{ t.label }}
      </button>
    </div>
    <div class="mt-6">
      <MovieGrid :items="items" :pending="pending" :error="error" empty-title="No movies found" @retry="refresh()" />
      <Pagination v-if="meta" :page="meta.page" :total-pages="meta.total_pages" @change="go({ page: $event })" />
    </div>
  </div>
</template>
