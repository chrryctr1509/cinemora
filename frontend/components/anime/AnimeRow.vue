<script setup lang="ts">
import type { AnimeSummary } from '~/types/anime'

defineProps<{ title: string; items: AnimeSummary[]; pending?: boolean; seeAll?: string }>()
</script>

<template>
  <section v-if="pending || items.length" class="mx-auto max-w-7xl px-4 py-5">
    <div class="mb-3 flex items-end justify-between">
      <h2 class="text-xl font-semibold">{{ title }}</h2>
      <NuxtLink v-if="seeAll" :to="seeAll" class="shrink-0 pl-4 text-sm text-zinc-400 hover:text-crimson-400">See all</NuxtLink>
    </div>
    <ScrollRow :label="title">
      <template v-if="!items.length">
        <SkeletonCard v-for="n in 8" :key="n" class="w-36 shrink-0 sm:w-40" />
      </template>
      <AnimeCard v-for="a in items" v-else :key="a.slug" :item="a" class="w-36 shrink-0 snap-start sm:w-40" />
    </ScrollRow>
  </section>
</template>
