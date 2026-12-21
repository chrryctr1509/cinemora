// Single place that builds TMDB image URLs. Returns null when TMDB has no image,
// so callers render the shared fallback instead of a broken <img>.
const BASE = 'https://image.tmdb.org/t/p/'

export type PosterSize = 'w185' | 'w342' | 'w500' | 'w780' | 'original'
export type BackdropSize = 'w780' | 'w1280' | 'original'
export type ProfileSize = 'w185' | 'h632' | 'original'
export type LogoSize = 'w92' | 'w185' | 'w300'

const build = (path: string | null | undefined, size: string): string | null =>
  path ? `${BASE}${size}${path.startsWith('/') ? path : `/${path}`}` : null

export const posterUrl = (path: string | null | undefined, size: PosterSize = 'w342') => build(path, size)
export const backdropUrl = (path: string | null | undefined, size: BackdropSize = 'w1280') => build(path, size)
export const profileUrl = (path: string | null | undefined, size: ProfileSize = 'w185') => build(path, size)
export const logoUrl = (path: string | null | undefined, size: LogoSize = 'w185') => build(path, size)
