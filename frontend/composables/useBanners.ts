import type { BannerAd } from '~/types/preroll'

const CLOSED_KEY = 'geflix-closed-ads'

/** Banners of the current page, loaded by the layout and shown by PageBanner. */
export function useBanners() {
  const banners = useState<BannerAd[]>('banners', () => [])
  const latest = useState('banners-path', () => '')
  const api = useApi()
  const { isPreview } = useAdPreview()

  // Popup and sticky ads stay away for the rest of the visit once closed.
  const closed = (): number[] => {
    try { return JSON.parse(sessionStorage.getItem(CLOSED_KEY) ?? '[]') } catch { return [] }
  }

  async function load(path: string) {
    if (isPreview()) return // the layout shows the draft instead
    latest.value = path
    banners.value = []
    if (path.startsWith('/admin')) return
    try {
      const { data } = await api.get<BannerAd[]>('/preroll/placements', { path })
      if (latest.value !== path) return // the visitor has moved on
      const hidden = closed()
      banners.value = data.filter((b) => !hidden.includes(b.id))
    } catch {
      // A page without its banner is still a working page.
    }
  }

  function close(id: number) {
    banners.value = banners.value.filter((b) => b.id !== id)
    try { sessionStorage.setItem(CLOSED_KEY, JSON.stringify([...closed(), id])) } catch { /* storage is off */ }
  }

  return { banners, load, close }
}
