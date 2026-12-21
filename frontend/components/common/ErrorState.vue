<script setup lang="ts">
import { TriangleAlert } from 'lucide-vue-next'
defineProps<{ message?: string }>()
defineEmits<{ retry: [] }>()
</script>

<template>
  <div role="alert" class="flex flex-col items-center justify-center rounded-xl border border-crimson-700/40 bg-crimson-700/10 px-6 py-12 text-center">
    <TriangleAlert class="h-9 w-9 text-crimson-400" />
    <p class="mt-3 max-w-md text-sm text-zinc-300">{{ message || 'Something went wrong. Please try again.' }}</p>
    <button type="button" class="mt-4 rounded-md bg-crimson-600 px-4 py-2 text-sm font-medium transition hover:bg-crimson-500" @click="$emit('retry')">
      Try again
    </button>
  </div>
</template>
