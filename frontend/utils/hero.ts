import type { AnimeDetail, AnimeSummary } from '~/types/anime'
import type { FilmDetail, FilmSummary } from '~/types/film'
import { filmHref } from '~/utils/format'
import { posterUrl } from '~/utils/image'

/** One banner slide; films and anime come from different catalogs but look the same here. */
export interface HeroSlide {
  key: string
  type: 'Movie' | 'TV Series' | 'Anime'
  title: string
  href: string
  poster: string | null
  backdrop: string | null
  rating: number | null
  released: string | null
  genres: string[]
  overview: string | null
}

/** [a1, a2], [b1], [c1, c2] -> a1 b1 c1 a2 c2 */
export function interleave<T>(...lists: T[][]): T[] {
  const length = Math.max(0, ...lists.map((l) => l.length))
  return Array.from({ length }, (_, i) => lists.flatMap((l) => l.slice(i, i + 1))).flat()
}

export function filmSlide(film: FilmSummary & Partial<FilmDetail>): HeroSlide {
  return {
    key: `${film.type}-${film.id}`,
    type: film.type === 'tv' ? 'TV Series' : 'Movie',
    title: film.title,
    href: filmHref(film),
    poster: posterUrl(film.poster_path, 'w500'),
    backdrop: posterUrl(film.poster_path, 'w342'),
    rating: film.rating ?? null,
    released: film.year ? String(film.year) : null,
    genres: film.genres ?? [],
    overview: film.overview ?? null,
  }
}

export function animeSlide(anime: AnimeSummary, detail?: AnimeDetail): HeroSlide {
  return {
    key: `anime-${anime.slug}`,
    type: 'Anime',
    title: anime.title,
    href: `/anime/${encodeURIComponent(anime.slug)}`,
    poster: anime.poster_url,
    backdrop: anime.poster_url,
    rating: detail?.rating ?? null,
    released: detail?.season ?? null,
    genres: detail?.genres ?? [],
    overview: detail?.overview ?? null,
  }
}
