<script setup lang="ts">
import type { Genre, MovieSummary } from '~/types/tmdb'

const api = useApi()
const route = useRoute()
const router = useRouter()

const { data: genreData } = await useAsyncData('genres', () => api.get<Genre[]>('/genres/movie'))
const genres = computed(() => genreData.value?.data ?? [])

const sorts = [
  { v: 'popularity.desc', l: 'Most popular' },
  { v: 'vote_average.desc', l: 'Highest rated' },
  { v: 'primary_release_date.desc', l: 'Newest' },
  { v: 'primary_release_date.asc', l: 'Oldest' },
  { v: 'revenue.desc', l: 'Highest revenue' },
]
const str = (k: string) => (typeof route.query[k] === 'string' ? (route.query[k] as string) : '')
const genre = computed(() => str('genre'))
const year = computed(() => str('year'))
const rating = computed(() => str('rating'))
const sort = computed(() => (sorts.some((s) => s.v === str('sort')) ? str('sort') : 'popularity.desc'))
const page = computed(() => Math.max(1, Number(str('page')) || 1))

const { items, meta, pending, error, refresh } = useApiList<MovieSummary>(
  'discover', '/movies/discover',
  () => ({ page: page.value, genre: genre.value || undefined, year: year.value || undefined, min_rating: rating.value || undefined, sort_by: sort.value }),
)

const yearInput = ref(year.value)
const debouncedYear = refDebounced(yearInput, 500)
watch(debouncedYear, (y) => { if (y === '' || /^\d{4}$/.test(y)) set({ year: y || undefined }) })

function set(q: Record<string, string | undefined>) {
  router.push({ query: { ...route.query, ...q, page: q.page ?? '1' } })
}
const reset = () => { yearInput.value = ''; router.push({ query: {} }) }
useHead({ title: 'Discover — CINEMORA' })
</script>

<template>
  <div class="mx-auto max-w-7xl px-4 py-8">
    <h1 class="text-3xl font-bold">Discover</h1>

    <div class="mt-5 flex flex-wrap gap-2" aria-label="Genres">
      <button type="button" class="chip" :class="!genre && 'chip-on'" @click="set({ genre: undefined })">All</button>
      <button v-for="g in genres" :key="g.id" type="button" class="chip" :class="genre === String(g.id) && 'chip-on'" @click="set({ genre: String(g.id) })">{{ g.name }}</button>
    </div>

    <div class="mt-4 flex flex-wrap items-end gap-4">
      <label class="field">Release year
        <input v-model="yearInput" inputmode="numeric" maxlength="4" placeholder="e.g. 2021" class="input w-28" />
      </label>
      <label class="field">Minimum rating
        <select class="input" :value="rating" @change="set({ rating: ($event.target as HTMLSelectElement).value || undefined })">
          <option value="">Any</option>
          <option v-for="r in [5, 6, 7, 8, 9]" :key="r" :value="String(r)">{{ r }}+</option>
        </select>
      </label>
      <label class="field">Sort by
        <select class="input" :value="sort" @change="set({ sort: ($event.target as HTMLSelectElement).value })">
          <option v-for="s in sorts" :key="s.v" :value="s.v">{{ s.l }}</option>
        </select>
      </label>
      <button type="button" class="text-sm text-zinc-400 hover:text-crimson-400" @click="reset">Reset filters</button>
    </div>

    <div class="mt-6">
      <MovieGrid :items="items" :pending="pending" :error="error" empty-title="No movies match these filters" empty-description="Try removing a filter or widening the year." @retry="refresh()" />
      <Pagination v-if="meta" :page="meta.page" :total-pages="meta.total_pages" @change="router.push({ query: { ...route.query, page: String($event) } })" />
    </div>
  </div>
</template>

<style scoped>
.chip { @apply rounded-full border border-white/10 px-3.5 py-1.5 text-sm transition hover:border-crimson-500; }
.chip-on { @apply border-crimson-500 bg-crimson-600; }
.field { @apply flex flex-col gap-1 text-xs text-zinc-400; }
.input { @apply rounded-md border border-white/10 bg-ink-800 px-3 py-2 text-sm text-zinc-100 outline-none focus:border-crimson-500; }
</style>
