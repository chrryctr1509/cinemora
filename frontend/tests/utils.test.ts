import { describe, expect, it } from 'vitest'
import { posterUrl } from '~/utils/image'
import { filmHref, formatRating, formatRuntime } from '~/utils/format'
import { errorMessage } from '~/utils/errors'

describe('posterUrl', () => {
  it('builds sized URLs, tolerating a missing leading slash', () => {
    expect(posterUrl('/abc.jpg')).toBe('https://image.tmdb.org/t/p/w342/abc.jpg')
    expect(posterUrl('abc.jpg', 'w500')).toBe('https://image.tmdb.org/t/p/w500/abc.jpg')
  })
  it('returns null for null/empty paths so the fallback renders', () => {
    expect(posterUrl(null)).toBeNull()
    expect(posterUrl('')).toBeNull()
  })
})

describe('formatters', () => {
  it('formats runtime', () => {
    expect(formatRuntime(155)).toBe('2h 35m')
    expect(formatRuntime(45)).toBe('45m')
    expect(formatRuntime(0)).toBe('')
    expect(formatRuntime(null)).toBe('')
  })
  it('formats rating', () => {
    expect(formatRating(7.84)).toBe('7.8')
    expect(formatRating(null)).toBe('NR')
  })
  it('links movies and series to their own pages', () => {
    expect(filmHref({ id: 1, type: 'movie' })).toBe('/movies/1')
    expect(filmHref({ id: 2, type: 'tv' })).toBe('/tv/2')
  })
})

describe('errorMessage', () => {
  it('uses the backend message when present, else the fallback', () => {
    expect(errorMessage({ data: { message: 'Limit reached' } })).toBe('Limit reached')
    expect(errorMessage(new Error('boom'))).toMatch(/something went wrong/i)
    expect(errorMessage(null, 'x')).toBe('x')
  })
})
