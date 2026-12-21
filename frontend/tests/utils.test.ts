import { describe, expect, it } from 'vitest'
import { backdropUrl, logoUrl, posterUrl, profileUrl } from '~/utils/image'
import { formatDate, formatRating, formatRuntime, formatYear } from '~/utils/format'
import { pickTrailer, toMediaCard } from '~/utils/media'
import { errorMessage } from '~/utils/errors'

describe('image utility', () => {
  it('builds sized URLs from TMDB paths', () => {
    expect(posterUrl('/abc.jpg')).toBe('https://image.tmdb.org/t/p/w342/abc.jpg')
    expect(posterUrl('/abc.jpg', 'w500')).toBe('https://image.tmdb.org/t/p/w500/abc.jpg')
    expect(backdropUrl('/b.jpg')).toBe('https://image.tmdb.org/t/p/w1280/b.jpg')
    expect(profileUrl('/p.jpg')).toBe('https://image.tmdb.org/t/p/w185/p.jpg')
    expect(logoUrl('/l.png', 'w92')).toBe('https://image.tmdb.org/t/p/w92/l.png')
  })
  it('returns null for null/empty paths so the fallback renders', () => {
    expect(posterUrl(null)).toBeNull()
    expect(backdropUrl(undefined)).toBeNull()
    expect(profileUrl('')).toBeNull()
  })
  it('tolerates a missing leading slash', () => {
    expect(posterUrl('abc.jpg')).toBe('https://image.tmdb.org/t/p/w342/abc.jpg')
  })
})

describe('formatters', () => {
  it('formats runtime', () => {
    expect(formatRuntime(155)).toBe('2h 35m')
    expect(formatRuntime(45)).toBe('45m')
    expect(formatRuntime(0)).toBe('')
    expect(formatRuntime(null)).toBe('')
  })
  it('formats year, date and rating', () => {
    expect(formatYear('2021-10-22')).toBe('2021')
    expect(formatYear('')).toBe('')
    expect(formatDate('2021-10-22')).toBe('October 22, 2021')
    expect(formatDate(null)).toBe('TBA')
    expect(formatDate('garbage')).toBe('TBA')
    expect(formatRating(7.84)).toBe('7.8')
    expect(formatRating(0)).toBe('NR')
  })
})

describe('media mapping', () => {
  it('maps movies and tv to the same card shape with correct links', () => {
    const base = { overview: null, poster_path: '/p.jpg', backdrop_path: null, vote_average: 8, vote_count: 1, popularity: 1, genre_ids: [] }
    expect(toMediaCard({ ...base, id: 1, title: 'Dune', release_date: '2021-10-22' })).toMatchObject({ title: 'Dune', year: '2021', href: '/movies/1' })
    expect(toMediaCard({ ...base, id: 2, name: 'Show', first_air_date: '2019-01-01' })).toMatchObject({ title: 'Show', year: '2019', href: '/tv/2' })
  })
  it('prefers a trailer, falls back to the first video, else null', () => {
    expect(pickTrailer([{ key: 'a', type: 'Teaser' }, { key: 'b', type: 'Trailer' }])).toMatchObject({ key: 'b' })
    expect(pickTrailer([{ key: 'a', type: 'Teaser' }])).toMatchObject({ key: 'a' })
    expect(pickTrailer([])).toBeNull()
  })
})

describe('errorMessage', () => {
  it('uses the backend message when present, else the fallback', () => {
    expect(errorMessage({ data: { message: 'TMDB request timed out' } })).toBe('TMDB request timed out')
    expect(errorMessage(new Error('boom'))).toMatch(/something went wrong/i)
    expect(errorMessage(null, 'x')).toBe('x')
  })
})
