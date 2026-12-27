<script setup lang="ts">
import type { AnimeSection } from '~/types/anime'

const { items: sections, pending, error, refresh } = useApiList<AnimeSection>('anime-home', '/anime/home')
</script>

<template>
  <ErrorState v-if="error" :message="errorMessage(error)" @retry="refresh()" />
  <div v-else-if="pending && !sections.length" class="grid grid-cols-2 gap-4 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 xl:grid-cols-6">
    <SkeletonCard v-for="n in 12" :key="n" />
  </div>
  <EmptyState v-else-if="!sections.length" title="No anime found" />
  <div v-else class="space-y-10">
    <section v-for="s in sections" :key="s.name">
      <h2 class="mb-3 text-xl font-semibold">{{ s.name }}</h2>
      <ScrollRow :label="s.name">
        <AnimeCard v-for="a in s.items" :key="a.slug" :item="a" class="w-36 shrink-0 snap-start sm:w-40" />
      </ScrollRow>
    </section>
  </div>
</template>
