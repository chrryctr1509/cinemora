import type { FilmSummary } from '~/types/film'

export const filmHref = (film: Pick<FilmSummary, 'id' | 'type'>): string =>
  `/${film.type === 'tv' ? 'tv' : 'movies'}/${film.id}`

export function formatRuntime(minutes: number | null | undefined): string {
  if (!minutes || minutes <= 0) return ''
  const h = Math.floor(minutes / 60)
  const m = minutes % 60
  return h ? `${h}h ${m}m` : `${m}m`
}

export function formatRating(value: number | null | undefined): string {
  return value && value > 0 ? value.toFixed(1) : 'NR'
}
