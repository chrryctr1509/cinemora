export interface Genre { id: number; name: string }

export interface MovieSummary {
  id: number
  title: string
  overview: string | null
  poster_path: string | null
  backdrop_path: string | null
  release_date: string | null
  vote_average: number
  vote_count: number
  popularity: number
  genre_ids: number[]
}

export interface TVSummary {
  id: number
  name: string
  overview: string | null
  poster_path: string | null
  backdrop_path: string | null
  first_air_date: string | null
  vote_average: number
  vote_count: number
  popularity: number
  genre_ids: number[]
}

export interface ProductionCompany { id: number; name: string; logo_path: string | null }

export interface MovieDetail extends MovieSummary {
  tagline: string | null
  runtime: number | null
  status: string | null
  genres: Genre[]
  production_companies: ProductionCompany[]
}

export interface TVDetail extends TVSummary {
  tagline: string | null
  status: string | null
  number_of_seasons: number | null
  number_of_episodes: number | null
  genres: Genre[]
}

export interface CastMember { id: number; name: string; character: string | null; profile_path: string | null }
export interface CrewMember { id: number; name: string; job: string | null; profile_path: string | null }
export interface Credits { id: number; cast: CastMember[]; crew: CrewMember[] }

export interface Video { id: string; key: string; name: string; site: string; type: string; official: boolean }
export interface Videos { id: number; results: Video[] }

export interface PageMeta { page: number; total_pages: number; total_results: number }

export interface WatchProvider { provider_id: number; provider_name: string; logo_path: string | null; display_priority: number }
export interface WatchProviders {
  region: string
  available_regions: string[]
  link: string | null
  flatrate: WatchProvider[]
  free: WatchProvider[]
  ads: WatchProvider[]
  rent: WatchProvider[]
  buy: WatchProvider[]
}

export interface LibraryItem {
  slug: string
  tmdb_id: number
  title: string
  embed_url: string | null
  media_url: string | null
  source_url: string
  credit: string
  license: { name: string; url: string }
  source: { provider: 'youtube' | 'archive'; id: string; file: string | null }
  movie: MovieSummary | null
}
