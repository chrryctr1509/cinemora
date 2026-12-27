import { mount } from '@vue/test-utils'
import { describe, expect, it } from 'vitest'
import WatchPlayer from '~/components/movies/WatchPlayer.vue'

const item = {
  slug: 'sintel', film_id: 45745, year: 2010, overview: 'o', poster_path: null,
  title: 'Sintel', embed_url: null,
  media_url: 'https://archive.org/download/sintel/Sintel.mp4',
  source_url: 'https://archive.org/details/sintel', credit: 'c',
  license: { name: 'CC BY 3.0', url: 'https://creativecommons.org/licenses/by/3.0/' },
  source: { provider: 'archive' as const, id: 'sintel', file: 'Sintel.mp4' },
}

describe('WatchPlayer iOS media compatibility', () => {
  it('tries our own copy first, then the original source, with inline iPhone playback', () => {
    const wrapper = mount(WatchPlayer, { props: { item } })
    const video = wrapper.get('video')

    expect(wrapper.findAll('source').map((s) => s.attributes('src'))).toEqual(['/media/sintel.mp4', item.media_url])
    expect(video.attributes('playsinline')).toBeDefined()
    expect(video.attributes('webkit-playsinline')).toBeDefined()
    expect(video.attributes('x-webkit-airplay')).toBe('allow')
  })

  it('starts by itself only when asked to, for files and YouTube', () => {
    const youtube = { ...item, media_url: null, embed_url: 'https://www.youtube-nocookie.com/embed/x?rel=0' }
    expect(mount(WatchPlayer, { props: { item } }).get('video').attributes('autoplay')).toBeUndefined()
    expect(mount(WatchPlayer, { props: { item, autoplay: true } }).get('video').attributes('autoplay')).toBeDefined()
    expect(mount(WatchPlayer, { props: { item: youtube } }).get('iframe').attributes('src')).toBe(youtube.embed_url)
    expect(mount(WatchPlayer, { props: { item: youtube, autoplay: true } }).get('iframe').attributes('src')).toBe(`${youtube.embed_url}&autoplay=1`)
  })

  it('shows a recoverable error when Safari cannot load the media', async () => {
    const wrapper = mount(WatchPlayer, { props: { item } })
    await wrapper.findAll('source')[1]!.trigger('error')
    expect(wrapper.get('[role="alert"]').text()).toContain('Video gagal dimuat')
    expect(wrapper.get('button').text()).toContain('Coba lagi')
  })
})
