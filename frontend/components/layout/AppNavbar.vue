<script setup lang="ts">
import { Menu, X, Search, Loader2 } from 'lucide-vue-next'

const links = [
  { to: '/', label: 'Home' },
  { to: '/movies', label: 'Movies' },
  { to: '/tv', label: 'TV Series' },
  { to: '/discover', label: 'Discover' },
  { to: '/watch', label: 'Free to Watch' },
]
const route = useRoute()
const open = ref(false)
const query = ref('')
const focused = ref(false)
const { suggestions, loading } = useSearchSuggestions(query)
const box = ref<HTMLElement | null>(null)
onClickOutside(box, () => (focused.value = false))

watch(() => route.fullPath, () => { open.value = false; focused.value = false; query.value = '' })

function submit() {
  const q = query.value.trim()
  if (q) navigateTo({ path: '/search', query: { q } })
}
const isActive = (to: string) => (to === '/' ? route.path === '/' : route.path.startsWith(to))
</script>

<template>
  <header class="sticky top-0 z-40 border-b border-white/10 bg-ink-900/85 backdrop-blur">
    <div class="mx-auto flex h-16 max-w-7xl items-center gap-6 px-4">
      <NuxtLink to="/" class="text-xl font-bold tracking-[0.25em] text-crimson-500">CINEMORA</NuxtLink>

      <nav class="hidden items-center gap-1 md:flex" aria-label="Main">
        <NuxtLink v-for="l in links" :key="l.to" :to="l.to" class="rounded-md px-3 py-1.5 text-sm transition hover:text-white" :class="isActive(l.to) ? 'bg-white/10 text-white' : 'text-zinc-400'">
          {{ l.label }}
        </NuxtLink>
      </nav>

      <div ref="box" class="relative ml-auto hidden w-64 md:block">
        <form role="search" @submit.prevent="submit">
          <Search class="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-zinc-500" />
          <input v-model="query" type="search" placeholder="Search movies…" aria-label="Search movies" class="w-full rounded-full border border-white/10 bg-ink-800 py-1.5 pl-9 pr-8 text-sm outline-none transition focus:border-crimson-500" @focus="focused = true" />
          <Loader2 v-if="loading" class="absolute right-3 top-1/2 h-4 w-4 -translate-y-1/2 animate-spin text-zinc-500" />
        </form>
        <ul v-if="focused && suggestions.length" class="absolute left-0 right-0 top-full mt-2 overflow-hidden rounded-lg border border-white/10 bg-ink-800 shadow-2xl">
          <li v-for="s in suggestions" :key="s.id">
            <NuxtLink :to="`/movies/${s.id}`" class="flex items-center gap-3 px-3 py-2 text-sm hover:bg-white/5">
              <span class="h-12 w-8 shrink-0 overflow-hidden rounded bg-ink-700"><TmdbImage :src="posterUrl(s.poster_path, 'w185')" :alt="s.title" /></span>
              <span class="min-w-0"><span class="block truncate">{{ s.title }}</span><span class="text-xs text-zinc-500">{{ formatYear(s.release_date) }}</span></span>
            </NuxtLink>
          </li>
        </ul>
      </div>

      <button type="button" class="ml-auto rounded-md p-2 text-zinc-300 hover:bg-white/10 md:hidden" :aria-label="open ? 'Close menu' : 'Open menu'" :aria-expanded="open" @click="open = !open">
        <component :is="open ? X : Menu" class="h-5 w-5" />
      </button>
    </div>

    <div v-if="open" class="border-t border-white/10 px-4 pb-4 md:hidden">
      <form role="search" class="mt-3" @submit.prevent="submit">
        <input v-model="query" type="search" placeholder="Search movies…" aria-label="Search movies" class="w-full rounded-full border border-white/10 bg-ink-800 px-4 py-2 text-sm outline-none focus:border-crimson-500" />
      </form>
      <nav class="mt-2 flex flex-col" aria-label="Mobile">
        <NuxtLink v-for="l in links" :key="l.to" :to="l.to" class="rounded-md px-3 py-2 text-sm" :class="isActive(l.to) ? 'bg-white/10 text-white' : 'text-zinc-400'">{{ l.label }}</NuxtLink>
      </nav>
    </div>
  </header>
</template>
