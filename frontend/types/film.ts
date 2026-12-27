export interface FilmSummary {
  id: number
  type: 'movie' | 'tv'
  title: string
  year: number | null
  poster_path: string | null
}

export interface FilmDetail extends FilmSummary {
  overview: string | null
  rating: number | null
  runtime: number | null
  genres: string[]
  total_seasons: number | null
}

export interface Season {
  season: number
  episodes: { episode: number; title: string | null }[]
}

export interface PageMeta { page: number; total_pages: number; total_results: number }

export interface LibraryItem {
  slug: string
  film_id: number
  title: string
  year: number
  overview: string
  poster_path: string | null
  embed_url: string | null
  media_url: string | null
  source_url: string
  credit: string
  license: { name: string; url: string }
  source: { provider: 'youtube' | 'archive'; id: string; file: string | null }
}
