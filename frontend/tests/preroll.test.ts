import { flushPromises, mount, type VueWrapper } from '@vue/test-utils'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { ref } from 'vue'
import PrerollGate from '~/components/preroll/PrerollGate.vue'
import PrerollPlayer from '~/components/preroll/PrerollPlayer.vue'
import PageBanner from '~/components/preroll/PageBanner.vue'
import type { BannerAd, BannerPosition, DraftAd, PrerollAd } from '~/types/preroll'
import { youtubeId } from '~/utils/youtube'

const image: PrerollAd = {
  id: 1, kind: 'image', media_url: '/preroll/media/a.png', link_url: 'https://shop.test',
  position: 'bottom', width_percent: 50, duration_seconds: 10, skip_after_seconds: 3,
}
const get = vi.fn()
const preview = { select: vi.fn(), show: vi.fn(), draft: ref<DraftAd | null>(null), isPreview: () => false, failed: vi.fn() }

beforeEach(() => {
  vi.useFakeTimers()
  get.mockReset()
  vi.stubGlobal('useRuntimeConfig', () => ({ public: { apiBase: '/api' } }))
  vi.stubGlobal('useApi', () => ({ get }))
  vi.stubGlobal('useAdPreview', () => preview)
  Object.assign(preview, { isPreview: () => false, failed: vi.fn() })
  preview.draft.value = null
})
afterEach(() => {
  vi.useRealTimers()
  vi.unstubAllGlobals()
  vi.restoreAllMocks()
})

const skipButton = (w: VueWrapper) => w.findAll('button').find((b) => b.text().startsWith('Lewati'))!
const wait = (ms: number) => vi.advanceTimersByTimeAsync(ms)

describe('PrerollPlayer', () => {
  it('allows skipping only after the configured seconds', async () => {
    const w = mount(PrerollPlayer, { props: { ad: image } })
    await w.get('img').trigger('load')
    await wait(2000)
    expect(skipButton(w).attributes('disabled')).toBeDefined()
    expect(skipButton(w).text()).toBe('Lewati dalam 1')
    await skipButton(w).trigger('click')
    expect(w.emitted('done')).toBeUndefined()

    await wait(1000)
    await skipButton(w).trigger('click')
    expect(w.emitted('done')).toHaveLength(1)
    await wait(20000)
    expect(w.emitted('done')).toHaveLength(1)
  })

  it('ends by itself, and has no skip button when skipping is off', async () => {
    const w = mount(PrerollPlayer, { props: { ad: { ...image, skip_after_seconds: null } } })
    await w.get('img').trigger('load')
    expect(w.find('button').exists()).toBe(false)
    await wait(9500)
    expect(w.emitted('done')).toBeUndefined()
    await wait(500)
    expect(w.emitted('done')).toHaveLength(1)
  })

  it('applies size, position, upload address and a safe link', () => {
    const w = mount(PrerollPlayer, { props: { ad: image } })
    expect(w.classes()).toContain('items-end')
    expect(w.get('a').attributes('style')).toContain('width: 50%')
    expect(w.get('a').attributes('rel')).toContain('noopener')
    expect(w.get('img').attributes('src')).toBe('/api/preroll/media/a.png')
  })

  it('never holds up the film when the ad is broken or stuck', async () => {
    const broken = mount(PrerollPlayer, { props: { ad: { ...image, skip_after_seconds: null } } })
    await broken.get('img').trigger('error')
    expect(broken.emitted('done')).toHaveLength(1)

    const stuck = mount(PrerollPlayer, { props: { ad: { ...image, skip_after_seconds: null } } })
    await wait(8000)
    expect(stuck.emitted('done')).toHaveLength(1)
  })

  it('counts video time played, and falls back to silent playback', async () => {
    const play = vi.spyOn(HTMLMediaElement.prototype, 'play').mockRejectedValueOnce(new Error('blocked')).mockResolvedValue()
    const w = mount(PrerollPlayer, { props: { ad: { ...image, kind: 'video', duration_seconds: null } } })
    await flushPromises()
    const video = w.get('video').element as HTMLVideoElement
    expect(play).toHaveBeenCalledTimes(2)
    expect(video.muted).toBe(true)
    await w.findAll('button').find((b) => b.text() === 'Nyalakan suara')!.trigger('click')
    expect(video.muted).toBe(false)
    expect(w.text()).not.toContain('Nyalakan suara')

    await wait(4000) // buffering: nothing played yet
    expect(skipButton(w).attributes('disabled')).toBeDefined()
    Object.defineProperty(video, 'currentTime', { value: 3.1, configurable: true })
    await wait(250)
    expect(skipButton(w).attributes('disabled')).toBeUndefined()
    await w.get('video').trigger('ended')
    expect(w.emitted('done')).toHaveLength(1)
  })
})

describe('YouTube ads', () => {
  const origin = 'https://www.youtube-nocookie.com'
  const open = () => mount(PrerollPlayer, {
    attachTo: document.body,
    props: { ad: { ...image, kind: 'video', media_url: 'https://www.youtube.com/watch?v=uYQR5ktq7W0', duration_seconds: 15 } },
  })
  const say = (w: ReturnType<typeof open>, data: object, from = origin) => window.dispatchEvent(new MessageEvent('message', {
    data: JSON.stringify(data), origin: from, source: (w.get('iframe').element as HTMLIFrameElement).contentWindow,
  }))

  it('recognises the usual address forms only', () => {
    for (const url of ['https://www.youtube.com/watch?v=uYQR5ktq7W0&t=3', 'https://youtu.be/uYQR5ktq7W0?si=x', 'https://m.youtube.com/shorts/uYQR5ktq7W0', 'https://www.youtube.com/embed/uYQR5ktq7W0']) {
      expect(youtubeId(url)).toBe('uYQR5ktq7W0')
    }
    for (const url of ['https://youtube.com.evil.test/watch?v=uYQR5ktq7W0', 'https://www.youtube.com/@channel', 'https://cdn.test/a.mp4', '/preroll/media/a.mp4', '']) {
      expect(youtubeId(url)).toBeNull()
    }
  })

  it('follows the time YouTube reports for skip and duration', async () => {
    const w = open()
    expect(w.get('iframe').attributes('src')).toContain(`${origin}/embed/uYQR5ktq7W0?autoplay=1`)
    say(w, { event: 'infoDelivery', info: { currentTime: 14, duration: 200 } }, 'https://evil.test')
    await wait(250)
    expect(skipButton(w).attributes('disabled')).toBeDefined()
    say(w, { event: 'infoDelivery', info: { currentTime: 3.2, duration: 200 } })
    await wait(250)
    expect(skipButton(w).attributes('disabled')).toBeUndefined()
    say(w, { event: 'infoDelivery', info: { currentTime: 15 } })
    await wait(250)
    expect(w.emitted('done')).toEqual([[true]])
    w.unmount()
  })

  it('goes on to the film when YouTube refuses the video or never answers', async () => {
    const refused = open()
    say(refused, { event: 'onError', info: 150 })
    expect(refused.emitted('done')).toEqual([[false]])
    refused.unmount()
    const silent = open()
    await wait(8000)
    expect(silent.emitted('done')).toEqual([[false]])
    silent.unmount()
  })
})

describe('PrerollGate', () => {
  const open = () => mount(PrerollGate, { props: { page: 'tv' }, slots: { default: '<p class="film">film</p>' } })
  let scrollTo: (visible: boolean) => void
  beforeEach(() => vi.stubGlobal('IntersectionObserver', class {
    constructor(callback: (entries: { isIntersecting: boolean }[]) => void) {
      scrollTo = (visible) => callback([{ isIntersecting: visible }])
    }
    observe() {}
    disconnect() {}
  }))

  it('plays the ad by itself once visible, and keeps the film out until it is over', async () => {
    get.mockResolvedValue({ data: image })
    const w = open()
    await flushPromises()
    expect(get.mock.calls[0]!.slice(0, 2)).toEqual(['/preroll', { page: 'tv' }])
    scrollTo(false)
    await flushPromises()
    expect(w.findComponent(PrerollPlayer).exists()).toBe(false)
    scrollTo(true)
    await flushPromises()
    expect(w.find('.film').exists()).toBe(false)
    w.getComponent(PrerollPlayer).vm.$emit('done')
    await flushPromises()
    expect(w.find('.film').exists()).toBe(true)
  })

  it('in the admin preview plays the draft, resizes it in place, and never opens the film', async () => {
    preview.isPreview = () => true
    const w = open()
    preview.draft.value = { ...image, format: 'preroll' }
    await flushPromises()
    const player = w.getComponent(PrerollPlayer)
    preview.draft.value = { ...image, format: 'preroll', width_percent: 90 }
    await flushPromises()
    expect(w.getComponent(PrerollPlayer).element === player.element).toBe(true)
    expect(w.html()).toContain('width: 90%')
    player.vm.$emit('done', false)
    await flushPromises()
    expect(preview.failed).toHaveBeenCalled()
    expect(w.find('.film').exists()).toBe(false)
    expect(get).not.toHaveBeenCalled()
  })

  it('goes straight to the film without an ad or when the request fails', async () => {
    get.mockResolvedValueOnce({ data: null }).mockRejectedValueOnce(new Error('down'))
    for (const w of [open(), open()]) {
      await flushPromises()
      expect(w.find('.film').exists()).toBe(true)
    }
  })
})

describe('PageBanner', () => {
  const item = { media_url: '/preroll/media/b.png', link_url: 'https://shop.test', span: 12 }
  const banner = { id: 7, items: [item], stack_on_phone: true, position: 'top' as const, width_percent: 60, align: 'right' as const, height_px: 120 }
  function open(position: BannerPosition, list: BannerAd[]) {
    const banners = ref(list)
    const close = vi.fn((id: number) => { banners.value = banners.value.filter((b) => b.id !== id) })
    vi.stubGlobal('useBanners', () => ({ banners, close }))
    return { w: mount(PageBanner, { props: { position } }), close }
  }

  it('shows only the banner of its own position, at the chosen size', () => {
    const { w } = open('top', [banner])
    expect(w.get('img').attributes('src')).toBe('/api/preroll/media/b.png')
    expect(w.get('[style]').attributes('style')).toContain('width: 60%')
    expect(w.get('aside').classes()).toContain('justify-end')
    expect(w.get('img').attributes('style')).toContain('height: 120px')
    expect(w.get('a').attributes('rel')).toContain('noopener')
    expect(w.find('button').exists()).toBe(false)
    expect(open('bottom', [banner]).w.find('img').exists()).toBe(false)
  })

  it.each(['sticky', 'popup'] as const)('%s can be closed', async (position) => {
    const { w, close } = open(position, [{ ...banner, position }])
    await w.get('[aria-label="Tutup iklan"]').trigger('click')
    expect(close).toHaveBeenCalledWith(7)
    expect(w.find('img').exists()).toBe(false)
  })

  it('lays its images out in columns, leaving empty ones blank', async () => {
    const items = [{ ...item, span: 6 }, { media_url: '', link_url: '', span: 2 }, { media_url: 'https://cdn.test/c.png', link_url: '', span: 4 }]
    const { w } = open('top', [{ ...banner, items }])
    const cells = w.findAll('.grid > *')
    expect(cells.map((c) => c.attributes('style'))).toEqual([6, 2, 4].map((n) => expect.stringContaining(`span ${n} / span ${n}`)))
    expect(cells.map((c) => c.find('img').exists())).toEqual([true, false, true])
    expect(cells.map((c) => c.element.tagName)).toEqual(['A', 'DIV', 'DIV'])
    await w.findAll('img')[0]!.trigger('error') // one broken image leaves the others
    expect(w.findAll('img')).toHaveLength(1)
  })

  it('disappears when the image is broken', async () => {
    const { w } = open('middle', [{ ...banner, position: 'middle' }])
    await w.get('img').trigger('error')
    expect(w.find('img').exists()).toBe(false)
  })
})
