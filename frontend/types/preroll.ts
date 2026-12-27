export type PrerollPage = 'movie' | 'tv' | 'anime' | 'watch'
export type BannerPosition = 'top' | 'middle' | 'bottom' | 'sticky' | 'popup'

interface AdBase {
  id: number
  width_percent: number
}

interface Media {
  /** An https address, or "/preroll/media/…" on our own API for uploads. */
  media_url: string
  link_url: string
}

/** Plays in the player before the film. */
export interface PrerollAd extends AdBase, Media {
  kind: 'image' | 'video'
  position: 'top' | 'center' | 'bottom'
  /** null: a video plays to its end. */
  duration_seconds: number | null
  /** null: cannot be skipped. */
  skip_after_seconds: number | null
}

/** One column; `span` counts twelfths of the row. Without media it stays empty. */
export interface BannerItem extends Media {
  span: number
}

/** A row of images on the pages themselves. */
export interface BannerAd extends AdBase {
  items: BannerItem[]
  /** Phones show the columns below each other. */
  stack_on_phone: boolean
  position: BannerPosition
  align: 'left' | 'center' | 'right'
  /** null: the image keeps its proportions; otherwise it is cropped to fit. */
  height_px: number | null
}

/** An unsaved ad shown in the admin preview; `run` changes to play it again. */
export type DraftAd = ((PrerollAd & { format: 'preroll' }) | (BannerAd & { format: 'banner' })) & { run?: number; selected?: number }

/** What the admin page edits; visitors never receive these extra fields. */
interface Managed {
  name: string
  enabled: boolean
}
export type AdminAd =
  | (PrerollAd & Managed & { format: 'preroll'; pages: PrerollPage[] })
  | (BannerAd & Managed & { format: 'banner'; paths: string[] })
