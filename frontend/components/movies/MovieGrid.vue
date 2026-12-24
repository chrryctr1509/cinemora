<script setup lang="ts">
import type { FilmSummary } from '~/types/film'

defineProps<{
  items: FilmSummary[]
  pending?: boolean
  showType?: boolean
  error?: unknown
  emptyTitle?: string
  emptyDescription?: string
}>()
defineEmits<{ retry: [] }>()
</script>

<template>
  <ErrorState v-if="error" :message="errorMessage(error)" @retry="$emit('retry')" />
  <div v-else-if="pending && !items.length" class="grid grid-cols-2 gap-4 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 xl:grid-cols-6">
    <SkeletonCard v-for="n in 12" :key="n" />
  </div>
  <EmptyState v-else-if="!items.length" :title="emptyTitle || 'Nothing found'" :description="emptyDescription" />
  <div v-else class="grid grid-cols-2 gap-4 transition-opacity sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 xl:grid-cols-6" :class="pending && 'opacity-50'">
    <MovieCard v-for="m in items" :key="m.id" :item="m" :show-type="showType" />
  </div>
</template>
