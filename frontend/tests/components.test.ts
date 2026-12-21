import { mount } from '@vue/test-utils'
import { describe, expect, it } from 'vitest'
import MovieCard from '~/components/movies/MovieCard.vue'
import TmdbImage from '~/components/common/TmdbImage.vue'
import Pagination from '~/components/common/Pagination.vue'

const NuxtLink = { props: ['to'], template: '<a :href="to"><slot /></a>' }
const movie = { id: 7, title: 'Dune', overview: null, poster_path: '/p.jpg', backdrop_path: null, release_date: '2021-10-22', vote_average: 8.04, vote_count: 10, popularity: 1, genre_ids: [] }

describe('MovieCard', () => {
  it('renders title, year, rating, link and a lazy poster', () => {
    const w = mount(MovieCard, { props: { item: movie }, global: { stubs: { NuxtLink } } })
    expect(w.text()).toContain('Dune')
    expect(w.text()).toContain('2021')
    expect(w.text()).toContain('8.0')
    expect(w.find('a').attributes('href')).toBe('/movies/7')
    const img = w.find('img')
    expect(img.attributes('src')).toBe('https://image.tmdb.org/t/p/w342/p.jpg')
    expect(img.attributes('loading')).toBe('lazy')
  })
  it('shows the fallback (no <img>) when there is no poster', () => {
    const w = mount(MovieCard, { props: { item: { ...movie, poster_path: null } }, global: { stubs: { NuxtLink } } })
    expect(w.find('img').exists()).toBe(false)
    expect(w.find('[role=img]').exists()).toBe(true)
  })
})

describe('TmdbImage', () => {
  it('swaps to the fallback when the image fails to load', async () => {
    const w = mount(TmdbImage, { props: { src: 'https://x/y.jpg', alt: 'A' } })
    await w.find('img').trigger('error')
    expect(w.find('img').exists()).toBe(false)
    expect(w.find('[role=img]').exists()).toBe(true)
  })
})

describe('Pagination', () => {
  it('emits the requested page and disables prev on page 1', async () => {
    const w = mount(Pagination, { props: { page: 1, totalPages: 10 } })
    expect(w.find('[aria-label="Previous page"]').attributes('disabled')).toBeDefined()
    await w.find('[aria-label="Next page"]').trigger('click')
    expect(w.emitted('change')![0]).toEqual([2])
  })
  it('renders nothing for a single page and collapses long ranges', () => {
    expect(mount(Pagination, { props: { page: 1, totalPages: 1 } }).find('nav').exists()).toBe(false)
    const text = mount(Pagination, { props: { page: 250, totalPages: 500 } }).text()
    expect(text).toContain('…')
    expect(text).toContain('500')
  })
})

import WatchCard from '~/components/movies/WatchCard.vue'

describe('WatchCard', () => {
  const item = {
    slug: 'sintel', tmdb_id: 45745, title: 'Sintel', embed_url: 'https://x', media_url: null, source_url: 'https://y', credit: 'c',
    license: { name: 'CC BY 3.0', url: 'https://creativecommons.org/licenses/by/3.0/' },
    source: { provider: 'youtube' as const, id: 'abc', file: null },
    movie: { id: 45745, title: 'Sintel', overview: null, poster_path: '/s.jpg', backdrop_path: null, release_date: '2010-09-27', vote_average: 7, vote_count: 1, popularity: 1, genre_ids: [] },
  }
  it('links to the player, shows license and year', () => {
    const w = mount(WatchCard, { props: { item }, global: { stubs: { NuxtLink } } })
    expect(w.find('a').attributes('href')).toBe('/watch/sintel')
    expect(w.text()).toContain('Sintel')
    expect(w.text()).toContain('2010')
    expect(w.text()).toContain('CC BY 3.0')
    expect(w.text()).toContain('Free')
  })
  it('still renders when TMDB metadata is missing', () => {
    const w = mount(WatchCard, { props: { item: { ...item, movie: null } }, global: { stubs: { NuxtLink } } })
    expect(w.text()).toContain('Sintel')
    expect(w.find('[role=img]').exists()).toBe(true)
  })
})
