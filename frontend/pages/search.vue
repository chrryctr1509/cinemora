<script setup lang="ts">
import type { Genre, MovieSummary } from '~/types/tmdb'

const api = useApi()
const route = useRoute()
const router = useRouter()
const toast = useToast()

const { data: genreData } = await useAsyncData('genres', () => api.get<Genre[]>('/genres/movie'))
const genres = computed(() => genreData.value?.data ?? [])

const input = ref(typeof route.query.q === 'string' ? route.query.q : '')
const term = refDebounced(input, 400)
const { suggestions } = useSearchSuggestions(input)
const showSuggestions = ref(false)

const str = (k: string) => (typeof route.query[k] === 'string' ? (route.query[k] as string) : '')
const q = computed(() => str('q').trim())
const page = computed(() => Math.max(1, Number(str('page')) || 1))
const year = ref(str('year'))
const genre = ref(str('genre'))
const rating = ref(str('rating'))
const sort = ref(str('sort') || 'relevance')

// Keep the URL (source of truth for the query + page) in sync with the debounced input.
watch(term, (t) => {
  const next = t.trim()
  if (next !== q.value) router.push({ query: { ...route.query, q: next || undefined, page: undefined } })
})
watch(year, (y) => { if (y === '' || /^\d{4}$/.test(y)) router.push({ query: { ...route.query, year: y || undefined, page: undefined } }) })

const { items, meta, pending, error, refresh } = useApiList<MovieSummary>(
  'search', '/movies/search',
  () => ({ q: q.value, page: page.value, year: str('year') || undefined }),
  () => q.value.length > 0, // no query -> no request (the API would reject it)
)
const active = computed(() => q.value.length > 0)

watch(error, (e) => { if (e && active.value) toast.error(errorMessage(e)) })

// TMDB's text search has no genre/rating/sort params, so these refine the loaded page client-side.
const results = computed(() => {
  let r = items.value
  if (genre.value) r = r.filter((m) => m.genre_ids.includes(Number(genre.value)))
  if (rating.value) r = r.filter((m) => m.vote_average >= Number(rating.value))
  const s = sort.value
  if (s === 'rating') r = [...r].sort((a, b) => b.vote_average - a.vote_average)
  else if (s === 'newest') r = [...r].sort((a, b) => (b.release_date ?? '').localeCompare(a.release_date ?? ''))
  else if (s === 'popular') r = [...r].sort((a, b) => b.popularity - a.popularity)
  return r
})
const refined = computed(() => !!(genre.value || rating.value || sort.value !== 'relevance'))
useHead(() => ({ title: q.value ? `${q.value} — Search — CINEMORA` : 'Search — CINEMORA' }))
</script>

<template>
  <div class="mx-auto max-w-7xl px-4 py-8">
    <h1 class="text-3xl font-bold">Search</h1>

    <div class="relative mt-5 max-w-2xl">
      <input v-model="input" type="search" autofocus placeholder="Search for a movie title…" aria-label="Search movies" class="w-full rounded-lg border border-white/10 bg-ink-800 px-4 py-3 outline-none focus:border-crimson-500" @focus="showSuggestions = true" @blur="showSuggestions = false" />
      <ul v-if="showSuggestions && suggestions.length && input.trim() !== q" class="absolute left-0 right-0 top-full z-10 mt-1 overflow-hidden rounded-lg border border-white/10 bg-ink-800 shadow-2xl">
        <li v-for="s in suggestions" :key="s.id">
          <NuxtLink :to="`/movies/${s.id}`" class="block px-4 py-2 text-sm hover:bg-white/5" @mousedown.prevent>{{ s.title }} <span class="text-zinc-500">{{ formatYear(s.release_date) }}</span></NuxtLink>
        </li>
      </ul>
    </div>

    <div v-if="active" class="mt-4 flex flex-wrap items-end gap-4">
      <label class="field">Genre
        <select v-model="genre" class="input"><option value="">All</option><option v-for="g in genres" :key="g.id" :value="String(g.id)">{{ g.name }}</option></select>
      </label>
      <label class="field">Release year
        <input v-model="year" inputmode="numeric" maxlength="4" placeholder="e.g. 2021" class="input w-28" />
      </label>
      <label class="field">Minimum rating
        <select v-model="rating" class="input"><option value="">Any</option><option v-for="r in [5, 6, 7, 8, 9]" :key="r" :value="String(r)">{{ r }}+</option></select>
      </label>
      <label class="field">Sort by
        <select v-model="sort" class="input"><option value="relevance">Relevance</option><option value="popular">Popularity</option><option value="rating">Rating</option><option value="newest">Newest</option></select>
      </label>
    </div>
    <p v-if="active && refined" class="mt-2 text-xs text-zinc-500">Genre, rating and sort refine the results on this page. Use Discover to filter the whole catalog.</p>

    <div class="mt-6">
      <EmptyState v-if="!active" title="Search CINEMORA" description="Type at least a title to find movies." />
      <template v-else>
        <p v-if="meta && !error" class="mb-3 text-sm text-zinc-400">{{ meta.total_results.toLocaleString() }} results for “{{ q }}”</p>
        <MovieGrid :items="results" :pending="pending" :error="error" :empty-title="`No results for “${q}”`" empty-description="Check the spelling or try a different filter." @retry="refresh()" />
        <Pagination v-if="meta" :page="meta.page" :total-pages="meta.total_pages" @change="router.push({ query: { ...route.query, page: String($event) } })" />
      </template>
    </div>
  </div>
</template>

<style scoped>
.field { @apply flex flex-col gap-1 text-xs text-zinc-400; }
.input { @apply rounded-md border border-white/10 bg-ink-800 px-3 py-2 text-sm text-zinc-100 outline-none focus:border-crimson-500; }
</style>
