import { mount } from '@vue/test-utils'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import HeroCarousel from '~/components/movies/HeroCarousel.vue'
import { animeSlide, filmSlide, interleave } from '~/utils/hero'

const NuxtLink = { props: ['to'], template: '<a :href="to"><slot /></a>' }
const slides = [1, 2, 3].map((id) => filmSlide({
  id, type: 'movie', title: `Film ${id}`, year: 2020, poster_path: '/p.jpg', overview: 'o', rating: 7, genres: ['Action'],
}))
const create = (list = slides) => mount(HeroCarousel, { props: { slides: list }, global: { stubs: { NuxtLink } } })
const active = (w: ReturnType<typeof create>) => w.findAll('[aria-roledescription=slide]').findIndex((s) => s.classes('opacity-100'))

describe('HeroCarousel', () => {
  beforeEach(() => { vi.useFakeTimers() })
  afterEach(() => { vi.useRealTimers() })

  it('advances by itself, wraps around, and holds while hovered', async () => {
    const w = create()
    await vi.advanceTimersByTimeAsync(6000)
    expect(active(w)).toBe(1)
    await w.trigger('mouseenter')
    await vi.advanceTimersByTimeAsync(12000)
    expect(active(w)).toBe(1)
    await w.trigger('mouseleave')
    await vi.advanceTimersByTimeAsync(12000)
    expect(active(w)).toBe(0)
    w.unmount()
  })
  it('supports arrows, dots and pause', async () => {
    const w = create()
    await w.find('[aria-label="Previous slide"]').trigger('click')
    expect(active(w)).toBe(2)
    await w.find('[aria-label="Show Film 2"]').trigger('click')
    expect(active(w)).toBe(1)
    await w.find('[aria-label="Pause slideshow"]').trigger('click')
    await vi.advanceTimersByTimeAsync(12000)
    expect(active(w)).toBe(1)
    w.unmount()
  })
  it('has no controls for a single slide', () => {
    const w = create(slides.slice(0, 1))
    expect(w.findAll('button')).toHaveLength(0)
    w.unmount()
  })
  it('links movies, TV series and anime to their own pages, each with its type', () => {
    const w = create([
      slides[0]!,
      filmSlide({ id: 5, type: 'tv', title: 'Show', year: null, poster_path: null }),
      animeSlide({ slug: 'ranma-½', title: 'Ranma', poster_url: 'https://i0.wp.com/a.jpg?resize=247,350', format: 'TV', label: null }),
    ])
    expect(w.findAll('a').map((a) => a.attributes('href'))).toEqual(['/movies/1', '/tv/5', '/anime/ranma-%C2%BD'])
    const text = w.findAll('[aria-roledescription=slide]').map((s) => s.text())
    expect(['Movie', 'TV Series', 'Anime'].every((t, i) => text[i]!.includes(t))).toBe(true)
    expect(w.html()).toContain('a.jpg?resize=247,350')
    w.unmount()
  })
})

describe('interleave', () => {
  it('takes from each list in turn and copes with uneven or empty lists', () => {
    expect(interleave(['a1', 'a2'], ['b1'], [], ['c1', 'c2'])).toEqual(['a1', 'b1', 'c1', 'a2', 'c2'])
    expect(interleave()).toEqual([])
  })
})
