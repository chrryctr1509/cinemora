import type { WatchProvider, WatchProviders } from '~/types/tmdb'

export const REGIONS = [
  { code: 'ID', label: 'Indonesia' },
  { code: 'US', label: 'United States' },
  { code: 'GB', label: 'United Kingdom' },
  { code: 'SG', label: 'Singapore' },
  { code: 'MY', label: 'Malaysia' },
  { code: 'AU', label: 'Australia' },
  { code: 'JP', label: 'Japan' },
] as const

export interface WatchGroup { key: 'flatrate' | 'free' | 'ads' | 'rent' | 'buy'; label: string; providers: WatchProvider[] }

const LABELS: Record<WatchGroup['key'], string> = {
  flatrate: 'Stream', free: 'Free', ads: 'Free with ads', rent: 'Rent', buy: 'Buy',
}

/** Only groups that have providers, in display order. */
export function watchGroups(p: WatchProviders | null | undefined): WatchGroup[] {
  if (!p) return []
  return (Object.keys(LABELS) as WatchGroup['key'][])
    .filter((k) => p[k].length > 0)
    .map((k) => ({ key: k, label: LABELS[k], providers: p[k] }))
}

export const isValidRegion = (code: unknown): code is string =>
  typeof code === 'string' && REGIONS.some((r) => r.code === code)
