<script setup lang="ts">
import type { FilmSummary } from '~/types/film'

const route = useRoute()
const router = useRouter()
const toast = useToast()

const q = computed(() => (typeof route.query.q === 'string' ? route.query.q.trim() : ''))
const page = computed(() => Math.max(1, Number(route.query.page) || 1))
const input = ref(q.value)
watch(q, (v) => (input.value = v))

// Runs on submit, not while typing: every new search costs one request of the daily quota.
function submit() {
  const next = input.value.trim()
  if (next && next !== q.value) router.push({ query: { q: next } })
}

const { items, meta, pending, error, refresh } = useApiList<FilmSummary>(
  'search', '/search',
  () => ({ q: q.value, page: page.value }),
  () => q.value.length > 0, // no query -> no request (the API would reject it)
)
watch(error, (e) => { if (e && q.value) toast.error(errorMessage(e)) })

const types = [{ key: '', label: 'All' }, { key: 'movie', label: 'Movies' }, { key: 'tv', label: 'TV Series' }] as const
const type = ref<(typeof types)[number]['key']>('')
const results = computed(() => (type.value ? items.value.filter((i) => i.type === type.value) : items.value))
useHead(() => ({ title: q.value ? `${q.value} — Search — GEFLIX` : 'Search — GEFLIX' }))
</script>

<template>
  <div class="mx-auto max-w-7xl px-4 py-8">
    <h1 class="text-3xl font-bold">Search</h1>
    <form role="search" class="mt-5 flex max-w-2xl gap-2" @submit.prevent="submit">
      <input v-model="input" type="search" autofocus maxlength="200" placeholder="Search for a movie or TV series…" aria-label="Search movies and TV series" class="min-w-0 flex-1 rounded-lg border border-white/10 bg-ink-800 px-4 py-3 outline-none focus:border-crimson-500" />
      <button type="submit" class="rounded-lg bg-crimson-600 px-5 text-sm font-semibold transition hover:bg-crimson-500">Search</button>
    </form>

    <PageBanner position="middle" />
    <EmptyState v-if="!q" class="mt-6" title="Search GEFLIX" description="Type a title, then press Enter." />
    <template v-else>
      <div class="mt-4 flex flex-wrap gap-2">
        <button v-for="t in types" :key="t.key" type="button" :aria-pressed="type === t.key" class="rounded-full border px-4 py-1.5 text-sm transition" :class="type === t.key ? 'border-crimson-500 bg-crimson-600' : 'border-white/10 hover:border-crimson-500'" @click="type = t.key">{{ t.label }}</button>
      </div>
      <p v-if="type" class="mt-2 text-xs text-zinc-500">This filters the results on the current page.</p>
      <div class="mt-6">
        <p v-if="meta && !error" class="mb-3 text-sm text-zinc-400">{{ meta.total_results.toLocaleString('en-US') }} results for “{{ q }}”</p>
        <MovieGrid show-type :items="results" :pending="pending" :error="error" :empty-title="`No results for “${q}”`" empty-description="Check the spelling or try a different filter." @retry="refresh()" />
        <Pagination v-if="meta" :page="meta.page" :total-pages="meta.total_pages" @change="router.push({ query: { q, page: String($event) } })" />
      </div>
    </template>
  </div>
</template>
