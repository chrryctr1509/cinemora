<script setup lang="ts">
import FilmImage from '~/components/common/FilmImage.vue'
import type { AnimeSummary } from '~/types/anime'

defineProps<{ item: AnimeSummary }>()
</script>

<template>
  <NuxtLink :to="`/anime/${encodeURIComponent(item.slug)}`" class="group block" :aria-label="item.title">
    <div class="relative aspect-[2/3] overflow-hidden rounded-lg bg-ink-800 ring-1 ring-white/5 transition duration-300 group-hover:-translate-y-1 group-hover:ring-crimson-500/60 group-hover:shadow-[0_12px_30px_-8px_rgba(200,16,46,0.45)]">
      <FilmImage :src="item.poster_url" :alt="item.title" />
      <span v-if="item.format" class="absolute left-2 top-2 rounded bg-black/70 px-1.5 py-0.5 text-xs font-medium backdrop-blur">{{ item.format }}</span>
    </div>
    <h3 class="mt-2 line-clamp-1 text-sm font-medium group-hover:text-crimson-400">{{ item.title }}</h3>
    <p v-if="item.label" class="text-xs text-zinc-500">{{ item.label }}</p>
  </NuxtLink>
</template>
