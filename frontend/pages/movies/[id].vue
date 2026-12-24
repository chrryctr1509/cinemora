<script setup lang="ts">
import { Play } from 'lucide-vue-next'
import type { FilmDetail, LibraryItem } from '~/types/film'

const api = useApi()
const route = useRoute()
const id = Number(route.params.id)
if (!Number.isInteger(id) || id <= 0) throw createError({ statusCode: 404, statusMessage: 'Movie not found' })

const { data, error, refresh } = await useAsyncData(`movie-${id}`, async () => {
  const [detail, free] = await Promise.all([
    api.get<FilmDetail>(`/movies/${id}`),
    api.get<LibraryItem>(`/library/by-film/${id}`).catch(() => null), // 404 = not in free library
  ])
  return { movie: detail.data, free: free?.data ?? null }
})
if (error.value && (error.value as { statusCode?: number }).statusCode === 404) {
  throw createError({ statusCode: 404, statusMessage: 'Movie not found', fatal: true })
}
const movie = computed(() => data.value?.movie)
useHead(() => ({ title: movie.value ? `${movie.value.title} — CINEMORA` : 'CINEMORA' }))
</script>

<template>
  <div v-if="movie" class="pb-8">
    <FilmHeader :film="movie">
      <NuxtLink v-if="data?.free" :to="`/watch/${data.free.slug}`" class="mt-5 inline-flex items-center gap-2 rounded-md bg-crimson-600 px-5 py-2.5 text-sm font-semibold transition hover:bg-crimson-500">
        <Play class="h-4 w-4 fill-white" /> Watch free
      </NuxtLink>
    </FilmHeader>
    <MovieRow title="Recommendations" :path="`/movies/${movie.id}/recommendations`" />
  </div>
  <div v-else class="mx-auto max-w-7xl px-4 py-16"><ErrorState :message="errorMessage(error)" @retry="refresh()" /></div>
</template>
