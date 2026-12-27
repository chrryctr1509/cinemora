<script setup lang="ts">
import { onMounted, ref } from 'vue'
import type { AnimeSummary } from '~/types/anime'
import { animeSeasons, parseAnimeSeason } from '~/utils/anime'

const props = defineProps<{ slug: string; title: string }>()
const api = useApi()
const seasons = ref<{ slug: string; label: string }[]>([])
onMounted(async () => {
  try {
    const res = await api.get<AnimeSummary[]>('/anime/search', { q: parseAnimeSeason(props.title).base })
    seasons.value = animeSeasons(props.title, res.data)
  } catch {
    // Optional navigation: the page works without it.
  }
})
</script>

<template>
  <nav v-if="seasons.length > 1" aria-label="Seasons">
    <h2 class="mb-3 text-xl font-semibold">Seasons</h2>
    <div class="flex flex-wrap gap-2">
      <NuxtLink
        v-for="s in seasons"
        :key="s.slug"
        :to="`/anime/${encodeURIComponent(s.slug)}`"
        :aria-current="s.slug === slug ? 'page' : undefined"
        class="rounded-full border px-4 py-1.5 text-sm transition"
        :class="s.slug === slug ? 'border-crimson-500 bg-crimson-600' : 'border-white/10 hover:border-crimson-500'"
      >{{ s.label }}</NuxtLink>
    </div>
  </nav>
</template>
