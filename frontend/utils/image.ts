// Single place that builds poster URLs (Yanz posters live on the image.tmdb.org CDN).
// Returns null when there is no poster, so callers render the shared fallback.
const BASE = 'https://image.tmdb.org/t/p/'

export type PosterSize = 'w185' | 'w342' | 'w500' | 'w780' | 'w1280'

export const posterUrl = (path: string | null | undefined, size: PosterSize = 'w342'): string | null =>
  path ? `${BASE}${size}${path.startsWith('/') ? path : `/${path}`}` : null
