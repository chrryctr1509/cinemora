<script setup lang="ts">
import type { FilmSummary } from '~/types/film'

/** Full list page with "Load more". Give it a :key when the path can change. */
const props = defineProps<{ path: string; emptyTitle: string }>()

interface ListPage { items: FilmSummary[]; page: number; more: boolean }
const api = useApi()
const toast = useToast()
const loading = ref(false)

async function load(page: number): Promise<ListPage> {
  const res = await api.get<FilmSummary[]>(props.path, { page })
  return { items: res.data, page, more: Boolean((res.meta as { has_more?: boolean }).has_more) }
}
const { data, pending, error, refresh } = useAsyncData<ListPage>(`browse:${props.path}`, () => load(1))

async function loadMore() {
  if (!data.value || loading.value) return
  loading.value = true
  try {
    // A page can hold only titles already shown; look a little further before giving up.
    for (let tries = 0; tries < 3 && data.value.more; tries++) {
      const shown: FilmSummary[] = data.value.items
      const next: ListPage = await load(data.value.page + 1)
      const seen = new Set(shown.map((f) => f.id))
      const fresh = next.items.filter((f) => !seen.has(f.id))
      data.value = { ...next, items: [...shown, ...fresh] }
      if (fresh.length) break
    }
  } catch (e) {
    toast.error(errorMessage(e))
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div>
    <MovieGrid :items="data?.items ?? []" :pending="pending" :error="error" :empty-title="emptyTitle" @retry="refresh()" />
    <div v-if="data?.items.length && !error" class="mt-8 flex flex-col items-center gap-3">
      <p class="text-sm text-zinc-500" aria-live="polite">{{ data.items.length }} titles shown</p>
      <button v-if="data.more" type="button" :disabled="loading" class="rounded-md bg-crimson-600 px-6 py-3 text-sm font-semibold transition hover:bg-crimson-500 disabled:opacity-60" @click="loadMore">
        {{ loading ? 'Loading…' : 'Load more' }}
      </button>
    </div>
  </div>
</template>
