import type { AnimeSummary } from '~/types/anime'

/** Searches on licensed services. Availability of a title differs per service and region. */
export function officialAnimeLinks(title: string): { label: string; url: string }[] {
  const q = encodeURIComponent(title)
  return [
    { label: 'Crunchyroll', url: `https://www.crunchyroll.com/search?q=${q}` },
    { label: 'Bstation', url: `https://www.bilibili.tv/id/search-result?q=${q}` },
    { label: 'Muse Indonesia', url: `https://www.youtube.com/@MuseIndonesia/search?query=${q}` },
    { label: 'Netflix', url: `https://www.netflix.com/search?q=${q}` },
  ]
}

const ROMAN: Record<string, number> = { II: 2, III: 3, IV: 4, V: 5, VI: 6 }
const SEASON = /^(.+?):?\s+(?:season\s+(\d+)\b(?:.*?\bpart\s+(\d+))?.*|(final season)\b.*|(II|III|IV|V|VI))$/i

/** Splits "Dr. Stone: Season 4 Part 2" into its series name and season; no suffix means season 1. */
export function parseAnimeSeason(title: string): { base: string; order: number; label: string } {
  const m = SEASON.exec(title.trim())
  if (!m) return { base: title.trim(), order: 1, label: 'Season 1' }
  const base = m[1]!
  if (m[4]) return { base, order: 1000, label: 'Final Season' }
  const season = m[2] ? Number(m[2]) : ROMAN[m[5]!.toUpperCase()]!
  const part = m[3] ? Number(m[3]) : 0
  return { base, order: season + part / 100, label: `Season ${season}${part ? ` Part ${part}` : ''}` }
}

/** The catalog lists every season as its own title; picks those of the same series, in order. */
export function animeSeasons(title: string, items: AnimeSummary[]): { slug: string; label: string }[] {
  const base = parseAnimeSeason(title).base.toLowerCase()
  return items
    .filter((i) => i.format !== 'Movie')
    .map((i) => ({ slug: i.slug, ...parseAnimeSeason(i.title) }))
    .filter((s) => s.base.toLowerCase() === base)
    .sort((a, b) => a.order - b.order)
    .map(({ slug, label }) => ({ slug, label }))
}
