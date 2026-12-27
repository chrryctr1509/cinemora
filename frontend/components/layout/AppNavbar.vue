<script setup lang="ts">
import { Menu, X, Search } from 'lucide-vue-next'

const links = [
  { to: '/', label: 'Home' },
  { to: '/movies', label: 'Movies' },
  { to: '/tv', label: 'TV Series' },
  { to: '/anime', label: 'Anime' },
  { to: '/watch', label: 'Free to Watch' },
]
const route = useRoute()
const open = ref(false)
const query = ref('')

watch(() => route.fullPath, () => { open.value = false; query.value = '' })

function submit() {
  const q = query.value.trim()
  if (q) navigateTo({ path: '/search', query: { q } })
}
const isActive = (to: string) => (to === '/' ? route.path === '/' : route.path.startsWith(to))
</script>

<template>
  <header class="sticky top-0 z-40 border-b border-white/10 bg-ink-900/85 backdrop-blur">
    <div class="mx-auto flex h-16 max-w-7xl items-center gap-6 px-4">
      <NuxtLink to="/" class="shrink-0">
        <img src="/logo.png" alt="GEFLIX" width="445" height="160" class="h-9 w-auto" />
      </NuxtLink>

      <nav class="hidden items-center gap-1 md:flex" aria-label="Main">
        <NuxtLink v-for="l in links" :key="l.to" :to="l.to" class="rounded-md px-3 py-1.5 text-sm transition hover:text-white" :class="isActive(l.to) ? 'bg-white/10 text-white' : 'text-zinc-400'">
          {{ l.label }}
        </NuxtLink>
      </nav>

      <div class="relative ml-auto hidden w-64 md:block">
        <form role="search" @submit.prevent="submit">
          <Search class="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-zinc-500" />
          <input v-model="query" type="search" placeholder="Search movies & TV…" aria-label="Search movies and TV series" class="w-full rounded-full border border-white/10 bg-ink-800 py-1.5 pl-9 pr-3 text-base lg:text-sm outline-none transition focus:border-crimson-500" />
        </form>
      </div>

      <button type="button" class="ml-auto rounded-md p-3 text-zinc-300 hover:bg-white/10 md:hidden" :aria-label="open ? 'Close menu' : 'Open menu'" :aria-expanded="open" @click="open = !open">
        <component :is="open ? X : Menu" class="h-5 w-5" />
      </button>
    </div>

    <div v-if="open" class="border-t border-white/10 px-4 pb-4 md:hidden">
      <form role="search" class="mt-3" @submit.prevent="submit">
        <input v-model="query" type="search" placeholder="Search movies & TV…" aria-label="Search movies and TV series" class="w-full rounded-full border border-white/10 bg-ink-800 px-4 py-2 text-base outline-none focus:border-crimson-500" />
      </form>
      <nav class="mt-2 flex flex-col" aria-label="Mobile">
        <NuxtLink v-for="l in links" :key="l.to" :to="l.to" class="rounded-md px-3 py-3 text-sm" :class="isActive(l.to) ? 'bg-white/10 text-white' : 'text-zinc-400'">{{ l.label }}</NuxtLink>
      </nav>
    </div>
  </header>
</template>
