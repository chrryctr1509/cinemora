<script setup lang="ts">
import type { FilmDetail } from '~/types/film'

const api = useApi()
const route = useRoute()
const id = Number(route.params.id)
if (!Number.isInteger(id) || id <= 0) throw createError({ statusCode: 404, statusMessage: 'Series not found' })

const { data, error, refresh } = await useAsyncData(`tv-${id}`, () => api.get<FilmDetail>(`/tv/${id}`))
if (error.value && (error.value as { statusCode?: number }).statusCode === 404) {
  throw createError({ statusCode: 404, statusMessage: 'Series not found', fatal: true })
}
const show = computed(() => data.value?.data)
useHead(() => ({ title: show.value ? `${show.value.title} — GEFLIX` : 'GEFLIX' }))
</script>

<template>
  <div v-if="show" class="pb-8">
    <SeasonList v-if="show.total_seasons" :series-id="show.id" :total="show.total_seasons" :title="show.title" />
    <PageBanner position="middle" />
    <FilmHeader :film="show" />
    <MovieRow title="Recommendations" :path="`/tv/${show.id}/recommendations`" />
  </div>
  <div v-else class="mx-auto max-w-7xl px-4 py-16"><ErrorState :message="errorMessage(error)" @retry="refresh()" /></div>
</template>
