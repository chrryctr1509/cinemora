<script setup lang="ts">
import { ExternalLink } from 'lucide-vue-next'
import type { WatchProviders } from '~/types/tmdb'

const props = defineProps<{ movieId: number }>()
const api = useApi()

const saved = useCookie<string>('cinemora_region', { default: () => 'ID', maxAge: 60 * 60 * 24 * 365 })
if (!isValidRegion(saved.value)) saved.value = 'ID'
const region = computed({ get: () => saved.value, set: (v: string) => { if (isValidRegion(v)) saved.value = v } })

const { data, pending, error, refresh } = await useAsyncData(
  () => `watch-${props.movieId}-${region.value}`,
  () => api.get<WatchProviders>(`/movies/${props.movieId}/watch-providers`, { region: region.value }),
  { watch: [region] },
)
const groups = computed(() => watchGroups(data.value?.data))
const regionLabel = computed(() => regionName(region.value))
const others = computed(() => (data.value?.data.available_regions ?? []).filter((c) => c !== region.value))
// Dropdown = supported defaults + any region where this title is actually available.
const options = computed(() => {
  const codes = new Set<string>([...REGIONS.map((r) => r.code), region.value, ...others.value])
  return [...codes].map((code) => ({ code, label: regionName(code) }))
})
</script>

<template>
  <section class="mx-auto max-w-7xl px-4 py-6">
    <div class="mb-4 flex flex-wrap items-center justify-between gap-3">
      <h2 class="text-xl font-semibold">Where to Watch</h2>
      <label class="flex items-center gap-2 text-xs text-zinc-400">Region
        <select v-model="region" class="rounded-md border border-white/10 bg-ink-800 px-2 py-1.5 text-sm text-zinc-100 outline-none focus:border-crimson-500" aria-label="Region">
          <option v-for="r in options" :key="r.code" :value="r.code">{{ r.label }}</option>
        </select>
      </label>
    </div>

    <ErrorState v-if="error" :message="errorMessage(error)" @retry="refresh()" />
    <div v-else-if="pending && !data" class="h-20 animate-pulse rounded-xl bg-ink-800" />
    <EmptyState v-else-if="!groups.length" title="Not available to stream here" :description="`No streaming, rental or purchase options were found for ${regionLabel}.${others.length ? ' It is available in these regions:' : ' It has no listed options in any region yet (it may be new or theatrical only).'}`">
      <div v-if="others.length" class="mt-4 flex max-w-lg flex-wrap justify-center gap-2">
        <button v-for="c in others" :key="c" type="button" class="rounded-full border border-white/10 px-3 py-1 text-sm transition hover:border-crimson-500" @click="region = c">{{ regionName(c) }}</button>
      </div>
    </EmptyState>
    <div v-else class="space-y-4" :class="pending && 'opacity-60'">
      <div v-for="g in groups" :key="g.key">
        <h3 class="mb-2 text-sm font-medium text-zinc-400">{{ g.label }}</h3>
        <ul class="flex flex-wrap gap-3">
          <li v-for="p in g.providers" :key="p.provider_id" class="flex w-20 flex-col items-center gap-1 text-center" :title="p.provider_name">
            <span class="h-12 w-12 overflow-hidden rounded-xl bg-ink-700 ring-1 ring-white/10">
              <TmdbImage :src="logoUrl(p.logo_path, 'w92')" :alt="p.provider_name" />
            </span>
            <span class="line-clamp-2 text-xs text-zinc-300">{{ p.provider_name }}</span>
          </li>
        </ul>
      </div>
      <a v-if="data?.data.link" :href="data.data.link" target="_blank" rel="noopener noreferrer" class="inline-flex items-center gap-1.5 text-sm text-crimson-400 hover:underline">
        See all options and links <ExternalLink class="h-3.5 w-3.5" />
      </a>
    </div>
    <p class="mt-4 text-xs text-zinc-500">
      Streaming availability data provided by
      <a href="https://www.justwatch.com" target="_blank" rel="noopener noreferrer" class="underline hover:text-zinc-300">JustWatch</a>
      via TMDB. CINEMORA does not host or stream any video.
    </p>
  </section>
</template>
