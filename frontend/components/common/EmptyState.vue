<script setup lang="ts">
import { SearchX } from 'lucide-vue-next'
defineProps<{ title: string; description?: string }>()
</script>

<template>
  <div class="flex flex-col items-center justify-center rounded-xl border border-dashed border-white/10 px-6 py-16 text-center">
    <SearchX class="h-10 w-10 text-zinc-600" />
    <h3 class="mt-4 text-lg font-semibold">{{ title }}</h3>
    <p v-if="description" class="mt-1 max-w-md text-sm text-zinc-400">{{ description }}</p>
    <slot />
  </div>
</template>
