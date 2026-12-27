<script setup lang="ts">
import type { AnimeSummary } from '~/types/anime'

/** Anime grid with "Load more". Give it a :key when the path or query can change. */
const props = defineProps<{ path: string; q?: string; emptyTitle: string }>()

interface ListPage { items: AnimeSummary[]; page: number; more: boolean }
const api = useApi()
const toast = useToast()
const loading = ref(false)

async function load(page: number): Promise<ListPage> {
  const res = await api.get<AnimeSummary[]>(props.path, props.q ? { q: props.q, page } : { page })
  return { items: res.data, page, more: Boolean(res.meta.has_more) }
}
const { data, pending, error, refresh } = useAsyncData<ListPage>(`${props.path}:${props.q ?? ''}`, () => load(1))

async function loadMore() {
  if (!data.value || loading.value) return
  loading.value = true
  try {
    const shown: AnimeSummary[] = data.value.items
    const next = await load(data.value.page + 1)
    const seen = new Set(shown.map((a) => a.slug)) // new releases shift the pages
    data.value = { ...next, items: [...shown, ...next.items.filter((a) => !seen.has(a.slug))] }
  } catch (e) {
    toast.error(errorMessage(e))
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <ErrorState v-if="error" :message="errorMessage(error)" @retry="refresh()" />
  <div v-else-if="pending && !data" class="grid grid-cols-2 gap-4 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 xl:grid-cols-6">
    <SkeletonCard v-for="n in 12" :key="n" />
  </div>
  <EmptyState v-else-if="!data?.items.length" :title="emptyTitle" />
  <div v-else>
    <div class="grid grid-cols-2 gap-4 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 xl:grid-cols-6">
      <AnimeCard v-for="a in data.items" :key="a.slug" :item="a" />
    </div>
    <div class="mt-8 flex flex-col items-center gap-3">
      <p class="text-sm text-zinc-500" aria-live="polite">{{ data.items.length }} titles shown</p>
      <button v-if="data.more" type="button" :disabled="loading" class="rounded-md bg-crimson-600 px-6 py-3 text-sm font-semibold transition hover:bg-crimson-500 disabled:opacity-60" @click="loadMore">
        {{ loading ? 'Loading…' : 'Load more' }}
      </button>
    </div>
  </div>
</template>
