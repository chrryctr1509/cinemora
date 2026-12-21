<script setup lang="ts">
import { computed } from 'vue'
import { Play } from 'lucide-vue-next'
import TmdbImage from '~/components/common/TmdbImage.vue'
import type { LibraryItem } from '~/types/tmdb'
import { posterUrl } from '~/utils/image'
import { formatYear } from '~/utils/format'

const props = defineProps<{ item: LibraryItem }>()
const year = computed(() => formatYear(props.item.movie?.release_date))
</script>

<template>
  <NuxtLink :to="`/watch/${item.slug}`" class="group block" :aria-label="`Watch ${item.title}`">
    <div class="relative aspect-[2/3] overflow-hidden rounded-lg bg-ink-800 ring-1 ring-white/5 transition duration-300 group-hover:-translate-y-1 group-hover:ring-crimson-500/60">
      <TmdbImage :src="posterUrl(item.movie?.poster_path, 'w342')" :alt="item.title" />
      <span class="absolute inset-0 flex items-center justify-center bg-black/0 transition group-hover:bg-black/40">
        <span class="flex h-14 w-14 scale-90 items-center justify-center rounded-full bg-crimson-600 opacity-0 shadow-lg transition group-hover:scale-100 group-hover:opacity-100"><Play class="h-6 w-6 fill-white" /></span>
      </span>
      <span class="absolute left-2 top-2 rounded bg-emerald-600/90 px-1.5 py-0.5 text-xs font-medium">Free</span>
    </div>
    <h3 class="mt-2 line-clamp-1 text-sm font-medium group-hover:text-crimson-400">{{ item.title }}</h3>
    <p class="text-xs text-zinc-500">{{ year || '—' }} · {{ item.license.name }}</p>
  </NuxtLink>
</template>
