import type { MovieSummary, TVSummary } from '~/types/tmdb'
import { formatYear } from '~/utils/format'

export interface MediaCardData {
  id: number
  title: string
  year: string
  rating: number
  poster: string | null
  href: string
}

/** Movies and TV series share one card; this maps both to a single shape. */
export function toMediaCard(item: MovieSummary | TVSummary): MediaCardData {
  if ('name' in item) {
    return {
      id: item.id, title: item.name, year: formatYear(item.first_air_date),
      rating: item.vote_average, poster: item.poster_path, href: `/tv/${item.id}`,
    }
  }
  return {
    id: item.id, title: item.title, year: formatYear(item.release_date),
    rating: item.vote_average, poster: item.poster_path, href: `/movies/${item.id}`,
  }
}

export function pickTrailer(videos: { key: string; type: string }[]): { key: string } | null {
  return videos.find((v) => v.type === 'Trailer') ?? videos[0] ?? null
}
