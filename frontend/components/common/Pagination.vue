<script setup lang="ts">
import { computed } from 'vue'
import { ChevronLeft, ChevronRight } from 'lucide-vue-next'

const props = defineProps<{ page: number; totalPages: number }>()
const emit = defineEmits<{ change: [page: number] }>()

/** Compact window: 1 … 4 5 [6] 7 8 … 500 */
const pages = computed<(number | '…')[]>(() => {
  const { page, totalPages } = props
  const set = new Set([1, totalPages, page - 1, page, page + 1].filter((p) => p >= 1 && p <= totalPages))
  const sorted = [...set].sort((a, b) => a - b)
  const out: (number | '…')[] = []
  sorted.forEach((p, i) => {
    if (i && p - sorted[i - 1] > 1) out.push('…')
    out.push(p)
  })
  return out
})
</script>

<template>
  <nav v-if="totalPages > 1" class="mt-8 flex flex-wrap items-center justify-center gap-1.5" aria-label="Pagination">
    <button type="button" class="pg" :disabled="page <= 1" aria-label="Previous page" @click="emit('change', page - 1)">
      <ChevronLeft class="h-4 w-4" />
    </button>
    <template v-for="(p, i) in pages" :key="i">
      <span v-if="p === '…'" class="px-1 text-zinc-500">…</span>
      <button v-else type="button" class="pg" :class="p === page && 'bg-crimson-600 border-crimson-600'" :aria-current="p === page ? 'page' : undefined" @click="emit('change', p)">
        {{ p }}
      </button>
    </template>
    <button type="button" class="pg" :disabled="page >= totalPages" aria-label="Next page" @click="emit('change', page + 1)">
      <ChevronRight class="h-4 w-4" />
    </button>
  </nav>
</template>

<style scoped>
.pg { @apply inline-flex h-9 min-w-9 items-center justify-center rounded-md border border-white/10 px-2 text-sm transition hover:border-crimson-500 disabled:opacity-40 disabled:hover:border-white/10; }
</style>
