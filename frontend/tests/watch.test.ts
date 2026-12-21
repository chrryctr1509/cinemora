import { describe, expect, it } from 'vitest'
import { isValidRegion, regionName, watchGroups } from '~/utils/watch'
import type { WatchProviders } from '~/types/tmdb'

const p = (id: number, name: string) => ({ provider_id: id, provider_name: name, logo_path: null, display_priority: id })
const base: WatchProviders = { region: 'ID', available_regions: [], link: null, flatrate: [], free: [], ads: [], rent: [], buy: [] }

describe('watchGroups', () => {
  it('returns only non-empty groups, in display order', () => {
    const groups = watchGroups({ ...base, buy: [p(3, 'C')], flatrate: [p(1, 'A')], rent: [p(2, 'B')] })
    expect(groups.map((g) => g.label)).toEqual(['Stream', 'Rent', 'Buy'])
    expect(groups[0].providers[0].provider_name).toBe('A')
  })
  it('is empty when nothing is available or data is missing', () => {
    expect(watchGroups(base)).toEqual([])
    expect(watchGroups(null)).toEqual([])
    expect(watchGroups(undefined)).toEqual([])
  })
})

describe('isValidRegion', () => {
  it('accepts supported regions only', () => {
    expect(isValidRegion('ID')).toBe(true)
    expect(isValidRegion('NL')).toBe(true)
    expect(isValidRegion('id')).toBe(false)
    expect(isValidRegion('IDN')).toBe(false)
    expect(isValidRegion(undefined)).toBe(false)
  })
})

describe('regionName', () => {
  it('uses our labels for defaults and Intl names for others', () => {
    expect(regionName('ID')).toBe('Indonesia')
    expect(regionName('NL')).toBe('Netherlands')
  })
})
