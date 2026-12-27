import type { DraftAd } from '~/types/preroll'

/** Name of the iframe in which the admin page shows the real site with an unsaved ad. */
export const PREVIEW_FRAME = 'geflix-ad-preview'

/** Inside that iframe, `draft` replaces every real ad. Only pages of our own origin can send one. */
export function useAdPreview() {
  const draft = useState<DraftAd | null>('ad-draft', () => null)
  const isPreview = () => import.meta.client && window.name === PREVIEW_FRAME && window.parent !== window
  const tellAdmin = (type: 'ready' | 'failed' | 'select', column?: number) =>
    window.parent.postMessage({ geflixPreview: type, column }, window.location.origin)

  function listen() {
    const onMessage = (event: MessageEvent) => {
      if (event.origin === window.location.origin && event.source === window.parent && event.data?.geflixDraft) {
        draft.value = event.data.geflixDraft
      }
    }
    window.addEventListener('message', onMessage)
    onScopeDispose(() => window.removeEventListener('message', onMessage))
    tellAdmin('ready')
  }

  /** Not scrollIntoView: that would scroll the admin page around the iframe too. */
  function show(el: HTMLElement | null) {
    if (!el) return
    const { top, height } = el.getBoundingClientRect()
    window.scrollBy({ top: top - (window.innerHeight - height) / 2 })
  }

  return {
    draft, isPreview, listen, show,
    /** A column was clicked in the preview: open its settings. */
    select: (column: number) => tellAdmin('select', column),
    failed: () => { if (isPreview()) tellAdmin('failed') },
  }
}
