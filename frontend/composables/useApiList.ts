import type { ApiResponse } from '~/types/api'
import type { PageMeta } from '~/types/tmdb'

/**
 * Reactive list fetch with loading + error state; refetches when path/query/enabled change.
 * When `enabled` is false no request is made (used by search with an empty query).
 */
export function useApiList<T>(
  key: string,
  path: MaybeRefOrGetter<string>,
  query?: MaybeRefOrGetter<Record<string, unknown> | undefined>,
  enabled: MaybeRefOrGetter<boolean> = true,
) {
  const api = useApi()
  const { data, pending, error, refresh } = useAsyncData(
    key,
    async (): Promise<ApiResponse<T[]>> =>
      toValue(enabled)
        ? api.get<T[]>(toValue(path), toValue(query))
        : { success: true, message: '', data: [], meta: {} },
    { watch: [() => toValue(path), () => JSON.stringify(toValue(query) ?? {}), () => toValue(enabled)] },
  )
  const items = computed<T[]>(() => data.value?.data ?? [])
  const meta = computed<PageMeta | null>(() => (data.value?.meta as unknown as PageMeta)?.page ? (data.value!.meta as unknown as PageMeta) : null)
  return { items, meta, pending, error, refresh }
}
