<script setup lang="ts">
import { User } from 'lucide-vue-next'
defineProps<{ name: string; role?: string | null; profile: string | null }>()
</script>

<template>
  <div class="w-28 shrink-0 text-center">
    <div class="mx-auto h-28 w-28 overflow-hidden rounded-full bg-ink-700 ring-1 ring-white/10">
      <TmdbImage v-if="profile" :src="profileUrl(profile, 'w185')" :alt="name" />
      <div v-else class="flex h-full items-center justify-center text-zinc-600"><User class="h-8 w-8" /></div>
    </div>
    <p class="mt-2 line-clamp-2 text-sm font-medium">{{ name }}</p>
    <p v-if="role" class="line-clamp-2 text-xs text-zinc-500">{{ role }}</p>
  </div>
</template>
