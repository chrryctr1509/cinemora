<script setup lang="ts">
const tabs = [{ key: 'featured', label: 'Featured' }, { key: 'latest', label: 'Latest' }] as const
const route = useRoute()
const router = useRouter()
const q = computed(() => (typeof route.query.q === 'string' ? route.query.q.trim() : ''))
const view = computed(() => (q.value ? '' : tabs.find((t) => t.key === route.query.view)?.key ?? 'featured'))
const input = ref(q.value)
watch(q, (v) => (input.value = v))

function submit() {
  const next = input.value.trim()
  if (next !== q.value) router.push({ query: next ? { q: next } : {} })
}
useHead(() => ({ title: q.value ? `${q.value} — Anime — GEFLIX` : 'Anime — GEFLIX' }))
</script>

<template>
  <div class="mx-auto max-w-7xl px-4 py-8">
    <h1 class="text-3xl font-bold">Anime</h1>
    <form role="search" class="mt-5 flex max-w-2xl gap-2" @submit.prevent="submit">
      <input v-model="input" type="search" maxlength="200" placeholder="Search anime…" aria-label="Search anime" class="min-w-0 flex-1 rounded-lg border border-white/10 bg-ink-800 px-4 py-3 outline-none focus:border-crimson-500" />
      <button type="submit" class="rounded-lg bg-crimson-600 px-5 text-sm font-semibold transition hover:bg-crimson-500">Search</button>
    </form>
    <div class="mt-4 flex flex-wrap gap-2" role="tablist">
      <button v-for="t in tabs" :key="t.key" type="button" role="tab" :aria-selected="view === t.key" class="rounded-full border px-4 py-1.5 text-sm transition" :class="view === t.key ? 'border-crimson-500 bg-crimson-600' : 'border-white/10 hover:border-crimson-500'" @click="router.push({ query: { view: t.key } })">
        {{ t.label }}
      </button>
    </div>
    <PageBanner position="middle" />
    <div class="mt-6">
      <AnimeBrowser v-if="q" :key="q" path="/anime/search" :q="q" :empty-title="`No anime found for “${q}”`" />
      <AnimeBrowser v-else-if="view === 'latest'" key="latest" path="/anime/latest" empty-title="No anime found" />
      <AnimeSections v-else />
    </div>
  </div>
</template>
