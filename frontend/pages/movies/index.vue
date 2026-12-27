<script setup lang="ts">
const tabs = [{ key: 'popular', label: 'Popular' }, { key: 'trending', label: 'Trending' }] as const
const route = useRoute()
const router = useRouter()
const category = computed(() => tabs.find((t) => t.key === route.query.category)?.key ?? 'popular')

useHead({ title: 'Movies — GEFLIX' })
</script>

<template>
  <div class="mx-auto max-w-7xl px-4 py-8">
    <h1 class="text-3xl font-bold">Movies</h1>
    <div class="mt-4 flex flex-wrap gap-2" role="tablist">
      <button v-for="t in tabs" :key="t.key" type="button" role="tab" :aria-selected="category === t.key" class="rounded-full border px-4 py-1.5 text-sm transition" :class="category === t.key ? 'border-crimson-500 bg-crimson-600' : 'border-white/10 hover:border-crimson-500'" @click="router.push({ query: { category: t.key } })">
        {{ t.label }}
      </button>
    </div>
    <PageBanner position="middle" />
    <FilmBrowser :key="category" class="mt-6" :path="`/movies/${category}`" empty-title="No movies found" />
  </div>
</template>
