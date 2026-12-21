import type { MovieSummary } from '~/types/tmdb'

/** Debounced movie search used by the search page and the navbar suggestions. */
export function useSearchSuggestions(query: Ref<string>, delay = 350) {
  const api = useApi()
  const debounced = refDebounced(query, delay)
  const suggestions = ref<MovieSummary[]>([])
  const loading = ref(false)

  watch(debounced, async (q) => {
    const term = q.trim()
    if (term.length < 2) { suggestions.value = []; return }
    loading.value = true
    try {
      const res = await api.get<MovieSummary[]>('/movies/search', { q: term })
      if (term === query.value.trim()) suggestions.value = res.data.slice(0, 6)
    } catch {
      suggestions.value = []
    } finally {
      loading.value = false
    }
  })
  return { suggestions, loading }
}
