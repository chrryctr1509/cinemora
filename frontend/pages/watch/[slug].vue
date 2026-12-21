<script setup lang="ts">
import { Info } from 'lucide-vue-next'
import type { LibraryItem } from '~/types/tmdb'

const api = useApi()
const route = useRoute()
const slug = String(route.params.slug)

const { data, error, refresh } = await useAsyncData(`watch-${slug}`, () => api.get<LibraryItem>(`/library/${slug}`))
if (error.value && (error.value as { statusCode?: number }).statusCode === 404) {
  throw createError({ statusCode: 404, statusMessage: 'Title not found in the free library', fatal: true })
}
const item = computed(() => data.value?.data)
useHead(() => ({ title: item.value ? `Watch ${item.value.title} — CINEMORA` : 'CINEMORA' }))
</script>

<template>
  <div v-if="item" class="mx-auto max-w-5xl px-4 py-8">
    <NuxtLink to="/watch" class="text-sm text-zinc-400 hover:text-crimson-400">← Free to Watch</NuxtLink>
    <h1 class="mt-3 text-3xl font-bold">{{ item.title }}</h1>

    <div class="mt-4 aspect-video overflow-hidden rounded-xl bg-black ring-1 ring-white/10">
      <video
        v-if="item.media_url"
        :src="item.media_url"
        :poster="backdropUrl(item.movie?.backdrop_path, 'w1280') ?? undefined"
        class="h-full w-full"
        controls
        playsinline
        preload="metadata"
        :aria-label="`${item.title} (full movie)`"
      >
        Your browser cannot play this video.
        <a :href="item.source_url">Open it on the Internet Archive</a>.
      </video>
      <iframe
        v-else-if="item.embed_url"
        :src="item.embed_url"
        :title="`${item.title} (full movie)`"
        class="h-full w-full"
        allow="autoplay; fullscreen; picture-in-picture; encrypted-media"
        allowfullscreen
        referrerpolicy="strict-origin-when-cross-origin"
      />
    </div>

    <div class="mt-5 grid gap-6 md:grid-cols-[1fr_auto]">
      <div>
        <p v-if="item.movie?.overview" class="max-w-3xl leading-relaxed text-zinc-300">{{ item.movie.overview }}</p>
        <p class="mt-4 text-xs text-zinc-500">
          {{ item.credit }} · Licensed under
          <a :href="item.license.url" target="_blank" rel="noopener noreferrer" class="underline hover:text-zinc-300">{{ item.license.name }}</a>.
          Streamed from <a :href="item.source_url" target="_blank" rel="noopener noreferrer" class="underline hover:text-zinc-300">{{ item.source.provider === 'youtube' ? 'the official YouTube channel' : 'the Internet Archive' }}</a>; CINEMORA does not host this video.
        </p>
      </div>
      <NuxtLink :to="`/movies/${item.tmdb_id}`" class="inline-flex h-fit items-center gap-2 rounded-md border border-white/15 px-4 py-2 text-sm transition hover:border-crimson-500">
        <Info class="h-4 w-4" /> Movie details
      </NuxtLink>
    </div>
  </div>
  <div v-else class="mx-auto max-w-5xl px-4 py-16"><ErrorState :message="errorMessage(error)" @retry="refresh()" /></div>
</template>
