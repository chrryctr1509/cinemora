<script setup lang="ts">
import { computed } from 'vue'
import { Star } from 'lucide-vue-next'
import TmdbImage from '~/components/common/TmdbImage.vue'
import type { MovieSummary, TVSummary } from '~/types/tmdb'
import { posterUrl } from '~/utils/image'
import { toMediaCard } from '~/utils/media'
import { formatRating } from '~/utils/format'

const props = defineProps<{ item: MovieSummary | TVSummary }>()
const card = computed(() => toMediaCard(props.item))
</script>

<template>
  <NuxtLink :to="card.href" class="group block" :aria-label="card.title">
    <div class="relative aspect-[2/3] overflow-hidden rounded-lg bg-ink-800 ring-1 ring-white/5 transition duration-300 group-hover:-translate-y-1 group-hover:ring-crimson-500/60 group-hover:shadow-[0_12px_30px_-8px_rgba(200,16,46,0.45)]">
      <TmdbImage :src="posterUrl(card.poster, 'w342')" :alt="card.title" />
      <span class="absolute left-2 top-2 inline-flex items-center gap-1 rounded bg-black/70 px-1.5 py-0.5 text-xs font-medium backdrop-blur">
        <Star class="h-3 w-3 fill-amber-400 text-amber-400" />{{ formatRating(card.rating) }}
      </span>
    </div>
    <h3 class="mt-2 line-clamp-1 text-sm font-medium group-hover:text-crimson-400">{{ card.title }}</h3>
    <p class="text-xs text-zinc-500">{{ card.year || 'TBA' }}</p>
  </NuxtLink>
</template>
