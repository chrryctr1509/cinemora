export interface AnimeSummary {
  slug: string
  title: string
  poster_url: string | null
  format: string | null
  label: string | null
}

export interface AnimeSection {
  name: string
  items: AnimeSummary[]
}

export interface AnimeDetail {
  slug: string
  title: string
  alternative_titles: string | null
  poster_url: string | null
  overview: string | null
  rating: number | null
  status: string | null
  format: string | null
  studio: string | null
  season: string | null
  duration: string | null
  total_episodes: number | null
  genres: string[]
  episodes: { episode: string; slug: string | null; released: string | null }[]
}
