<script setup lang="ts">
import type { Season } from '~/types/film'

const props = defineProps<{ seriesId: number; total: number }>()
const api = useApi()
// Loaded only when a season is picked: every season costs one request of the daily quota.
const selected = ref<number | null>(null)
const { data, pending, error, refresh } = useAsyncData(
  `seasons-${props.seriesId}`,
  async () => (selected.value ? (await api.get<Season>(`/tv/${props.seriesId}/seasons/${selected.value}`)).data : null),
  { watch: [selected], immediate: false },
)
</script>

<template>
  <section class="mx-auto max-w-7xl px-4 py-6">
    <h2 class="mb-3 text-xl font-semibold">Episodes</h2>
    <div class="flex flex-wrap gap-2">
      <button v-for="n in total" :key="n" type="button" :aria-pressed="selected === n" class="rounded-full border px-4 py-1.5 text-sm transition" :class="selected === n ? 'border-crimson-500 bg-crimson-600' : 'border-white/10 hover:border-crimson-500'" @click="selected = n">Season {{ n }}</button>
    </div>
    <div v-if="selected" class="mt-4">
      <ErrorState v-if="error" :message="errorMessage(error)" @retry="refresh()" />
      <p v-else-if="pending" class="text-sm text-zinc-500">Loading episodes…</p>
      <p v-else-if="!data?.episodes.length" class="text-sm text-zinc-500">No episodes listed for this season.</p>
      <ol v-else class="grid gap-2 sm:grid-cols-2 lg:grid-cols-3">
        <li v-for="e in data.episodes" :key="e.episode" class="flex gap-3 rounded-lg border border-white/10 bg-ink-800 px-3 py-2 text-sm">
          <span class="text-zinc-500">{{ e.episode }}</span>{{ e.title || `Episode ${e.episode}` }}
        </li>
      </ol>
    </div>
  </section>
</template>
