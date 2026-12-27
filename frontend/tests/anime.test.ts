import { flushPromises, mount } from '@vue/test-utils'
import { afterEach, describe, expect, it, vi } from 'vitest'
import AnimeCard from '~/components/anime/AnimeCard.vue'
import AnimePlayer from '~/components/anime/AnimePlayer.vue'
import { animeSeasons, officialAnimeLinks } from '~/utils/anime'

const PrerollGate = { template: '<div><slot /></div>' }
const NuxtLink = { props: ['to'], template: '<a :href="to"><slot /></a>' }

describe('AnimeCard', () => {
  it('links to the detail page with an encoded slug and shows the label', () => {
    const item = { slug: 'ranma-½-2024', title: 'Ranma', poster_url: null, format: 'TV', label: 'Ep 12' }
    const w = mount(AnimeCard, { props: { item }, global: { stubs: { NuxtLink } } })
    expect(w.find('a').attributes('href')).toBe('/anime/ranma-%C2%BD-2024')
    expect(w.text()).toContain('Ep 12')
    expect(w.find('[role=img]').exists()).toBe(true)
  })
})

describe('officialAnimeLinks', () => {
  it('encodes the title in every link', () => {
    for (const l of officialAnimeLinks('Re:Zero & Co')) expect(l.url).toMatch(/^https:\/\/.*=Re%3AZero%20%26%20Co$/)
  })
})

describe('AnimePlayer', () => {
  afterEach(() => vi.unstubAllGlobals())

  async function player(get: () => Promise<unknown>, apiBase = 'http://api.test/api', animePlayerLocked = false) {
    vi.stubGlobal('useRuntimeConfig', () => ({ public: { apiBase, animePlayerLocked } }))
    vi.stubGlobal('useApi', () => ({ get }))
    const w = mount(AnimePlayer, { props: { slug: 'a-1', title: 'A', episode: '1' }, global: { stubs: { PrerollGate } } })
    await flushPromises()
    return w
  }

  it('lists only the servers the episode has', async () => {
    const w = await player(async () => ({ data: { total: 2 } }))
    expect(w.findAll('option').map((o) => o.text())).toEqual(['Server 1', 'Server 2'])
  })

  it('keeps server 1 playable when the count is unknown', async () => {
    const w = await player(async () => { throw new Error('down') })
    expect(w.find('select').exists()).toBe(false)
    expect(w.get('iframe').attributes('src')).toContain('server=1')
  })

  it('uses a relative URL behind the production proxy', async () => {
    const w = await player(async () => ({ data: { total: 1 } }), '/api')
    expect(w.get('iframe').attributes('src')).toBe('/api/anime/episodes/a-1/player?server=1')
  })

  it('waits for a click when playback needs a login', async () => {
    const w = await player(async () => ({ data: { total: 1 } }), '/api', true)
    expect(w.find('iframe').exists()).toBe(false)
    await w.get('button').trigger('click')
    expect(w.get('iframe').attributes('src')).toContain('/a-1/player')
  })

  it('gives the provider its own origin, which its video player needs', async () => {
    const w = await player(async () => ({ data: { total: 1 } }))
    expect(w.get('iframe').attributes('sandbox')).toContain('allow-same-origin')
  })
})

describe('animeSeasons', () => {
  const item = (title: string, format = 'TV') => ({ slug: title, title, poster_url: null, format, label: null })
  const labels = (title: string, all: ReturnType<typeof item>[]) => animeSeasons(title, all).map((s) => s.label)

  it('orders seasons, parts and the final season, and skips other series', () => {
    const stone = ['Dr. Stone: Season 4 Part 2', 'Dr. Stone Season 4', 'Dr. Stone Season 1', 'Dr. Stone Season 3 Part 1']
    expect(labels('Dr. Stone Season 1', stone.map((t) => item(t))))
      .toEqual(['Season 1', 'Season 3 Part 1', 'Season 4', 'Season 4 Part 2'])
    const hero = ['Vigilante: Boku no Hero Academia Illegals Season 2', 'Boku no Hero Academia: Final Season', 'Boku no Hero Academia Season 2']
    expect(labels('Boku no Hero Academia Season 2', hero.map((t) => item(t)))).toEqual(['Season 2', 'Final Season'])
  })

  it('understands roman numerals and leaves out movies', () => {
    const all = [item('Overlord III'), item('Overlord'), item('Overlord II'), item('Overlord', 'Movie'), item('Overlord Movie 1: Fushisha no Ou', 'Movie')]
    expect(labels('Overlord II', all)).toEqual(['Season 1', 'Season 2', 'Season 3'])
  })
})
