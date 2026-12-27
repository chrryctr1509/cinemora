<script setup lang="ts">
import { ChevronDown, Pencil, Trash2 } from 'lucide-vue-next'
import type { AdminAd, BannerAd, BannerItem, BannerPosition, DraftAd, PrerollPage } from '~/types/preroll'

useHead({ title: 'Admin iklan — GEFLIX', meta: [{ name: 'robots', content: 'noindex' }] })

const PAGES: { value: PrerollPage; label: string }[] = [
  { value: 'movie', label: 'Movies' },
  { value: 'tv', label: 'TV Series' },
  { value: 'anime', label: 'Anime' },
  { value: 'watch', label: 'Free to Watch' },
]
// "/*" stands for every page below that path.
const SITE_PAGES = [
  { path: '/', label: 'Home' },
  { path: '/movies', label: 'Daftar Movies' },
  { path: '/movies/*', label: 'Detail film' },
  { path: '/tv', label: 'Daftar TV Series' },
  { path: '/tv/*', label: 'Detail TV' },
  { path: '/anime', label: 'Daftar Anime' },
  { path: '/anime/*', label: 'Detail anime' },
  { path: '/watch', label: 'Daftar Free to Watch' },
  { path: '/watch/*', label: 'Detail Free to Watch' },
  { path: '/search', label: 'Pencarian' },
]
const BANNER_POSITIONS: { value: BannerPosition; label: string; hint: string }[] = [
  { value: 'top', label: 'Atas', hint: 'Di bawah menu, sebelum isi halaman.' },
  { value: 'middle', label: 'Tengah', hint: 'Di antara isi halaman. Di halaman detail: di bawah pemutar.' },
  { value: 'bottom', label: 'Bawah', hint: 'Setelah isi halaman, sebelum footer.' },
  { value: 'sticky', label: 'Menempel di bawah layar', hint: 'Tetap terlihat saat halaman digulir. Setelah ditutup, tidak muncul lagi sampai tab browser ditutup.' },
  { value: 'popup', label: 'Popup', hint: 'Muncul di tengah layar. Setelah ditutup, tidak muncul lagi sampai tab browser ditutup.' },
]
// Column widths in twelfths, as in Bootstrap or the WordPress columns block.
const GRIDS = [[12], [6, 6], [4, 4, 4], [3, 3, 3, 3], [8, 4], [4, 8], [3, 6, 3]]
const SIZES = [{ value: 100, label: 'Penuh' }, { value: 75, label: 'Besar' }, { value: 50, label: 'Sedang' }, { value: 30, label: 'Kecil' }]
const MAX_UPLOAD_MB = 50

const api = useApi()
const toast = useToast()

const view = ref<'loading' | 'login' | 'ads'>('loading')
const password = ref('')
const loginError = ref('')
const busy = ref(false)
const ads = ref<AdminAd[]>([])

/** Runs one admin action; an expired session goes back to the login form. */
async function run(action: () => Promise<void>, onError: (message: string) => void = toast.error) {
  busy.value = true
  try {
    await action()
  } catch (e) {
    const code = (e as { data?: { error?: { code?: string } } }).data?.error?.code
    if (code === 'UNAUTHORIZED') view.value = 'login'
    else onError(errorMessage(e, 'Gagal menghubungi server. Coba lagi.'))
  } finally {
    busy.value = false
  }
}

async function load() {
  ads.value = (await api.admin<AdminAd[]>('GET', '/preroll')).data
  view.value = 'ads'
}
onMounted(() => run(load, (message) => { view.value = 'login'; loginError.value = message }))

function login() {
  loginError.value = ''
  return run(async () => {
    await api.admin('POST', '/login', { password: password.value })
    password.value = ''
    await load()
  }, (message) => { loginError.value = message })
}
const logout = () => run(async () => {
  await api.admin('POST', '/logout')
  form.value = null
  ads.value = []
  view.value = 'login'
})

// --- Form: the fields of both formats; `payload` keeps those the chosen format needs.
type Preroll = Extract<AdminAd, { format: 'preroll' }>
interface Form {
  id: number | null
  format: AdminAd['format']
  name: string
  enabled: boolean
  kind: Preroll['kind']
  media_url: string
  link_url: string
  width_percent: number
  // Before the film
  pages: PrerollPage[]
  position: Preroll['position']
  untilEnd: boolean
  duration: number
  skippable: boolean
  skipAfter: number
  // On the pages
  paths: string[]
  customPaths: string
  items: BannerItem[]
  stackOnPhone: boolean
  bannerPosition: BannerPosition
  align: BannerAd['align']
  fixedHeight: boolean
  height: number
}
const form = ref<Form | null>(null)
const column = ref(0) // the banner column being edited
const formEl = ref<HTMLElement | null>(null)

function edit(ad?: AdminAd) {
  const film = ad?.format === 'preroll' ? ad : undefined
  const banner = ad?.format === 'banner' ? ad : undefined
  const known = SITE_PAGES.map((p) => p.path)
  form.value = {
    id: ad?.id ?? null,
    format: ad?.format ?? 'banner',
    name: ad?.name ?? '',
    enabled: ad?.enabled ?? true,
    kind: film?.kind ?? 'image',
    media_url: film?.media_url ?? '',
    link_url: film?.link_url ?? '',
    width_percent: ad?.width_percent ?? 100,
    pages: [...(film?.pages ?? PAGES.map((p) => p.value))],
    position: film?.position ?? 'center',
    untilEnd: film ? film.duration_seconds === null : false,
    duration: film?.duration_seconds ?? 15,
    skippable: film ? film.skip_after_seconds !== null : true,
    skipAfter: film?.skip_after_seconds ?? 5,
    paths: banner ? banner.paths.filter((p) => known.includes(p)) : ['/'],
    customPaths: banner ? banner.paths.filter((p) => !known.includes(p)).join('\n') : '',
    items: banner ? banner.items.map((i) => ({ ...i })) : [{ media_url: '', link_url: '', span: 12 }],
    stackOnPhone: banner?.stack_on_phone ?? true,
    bannerPosition: banner?.position ?? 'top',
    align: banner?.align ?? 'center',
    fixedHeight: Boolean(banner?.height_px),
    height: banner?.height_px ?? 150,
  }
  column.value = 0
  findExampleAnime()
  nextTick(() => formEl.value?.scrollIntoView({ behavior: 'smooth', block: 'start' }))
}

/** Where the image and link fields write to: the chosen column of a banner, or the ad itself. */
const target = computed(() => (form.value?.format === 'banner' ? form.value.items[column.value] ?? form.value.items[0]! : form.value))

const spans = computed(() => form.value?.items.map((i) => i.span) ?? [])
const usedColumns = computed(() => spans.value.reduce((sum, n) => sum + n, 0))
function useGrid(grid: number[]) {
  if (!form.value) return
  // Images are kept as long as they still have a column.
  const old = form.value.items
  const lost = old.slice(grid.length).filter((i) => i.media_url)
  if (lost.length && !window.confirm(`${lost.length} gambar di kolom terakhir akan dilepas. Lanjutkan?`)) return
  form.value.items = grid.map((span, i) => ({ media_url: old[i]?.media_url ?? '', link_url: old[i]?.link_url ?? '', span }))
  column.value = Math.min(column.value, grid.length - 1)
}
const contentSection = ref<HTMLDetailsElement | null>(null)
function selectColumn(i: number) {
  if (!form.value?.items[i]) return
  column.value = i
  if (contentSection.value) contentSection.value.open = true
}

/** One path per line; a full address copied from the browser is reduced to its path. */
function parsePaths(text: string) {
  return text.split(/\s+/).filter(Boolean).map((line) => {
    const path = line.replace(/^https?:\/\/[^/]+/i, '').replace(/[?#].*$/, '')
    return path.startsWith('/') ? path : `/${path}`
  })
}

const payload = computed(() => {
  const f = form.value
  if (!f) return null
  const shared = { name: f.name, enabled: f.enabled, width_percent: f.width_percent }
  if (f.format === 'banner') {
    return {
      ...shared, format: f.format, position: f.bannerPosition, align: f.align, height_px: f.fixedHeight ? f.height : null,
      items: f.items, stack_on_phone: f.stackOnPhone,
      paths: [...new Set([...f.paths, ...parsePaths(f.customPaths)])],
    }
  }
  return {
    ...shared, format: f.format, media_url: f.media_url, link_url: f.link_url, kind: f.kind, pages: f.pages, position: f.position,
    duration_seconds: f.kind === 'video' && f.untilEnd ? null : f.duration,
    skip_after_seconds: f.skippable ? f.skipAfter : null,
  }
})
const problem = computed(() => {
  const p = payload.value
  if (!p) return ''
  const whole = (n: unknown, min: number, max: number) => Number.isInteger(n) && (n as number) >= min && (n as number) <= max
  if (!p.name.trim()) return 'Isi nama iklan.'
  const parts = p.format === 'banner' ? p.items : [p]
  if (!parts.some((i) => i.media_url)) return 'Unggah file atau isi URL-nya.'
  for (const [i, part] of parts.entries()) {
    const where = parts.length > 1 ? `Kolom ${i + 1}: ` : ''
    if (part.media_url && !part.media_url.startsWith('/') && !/^https:\/\/[^/\s]+/.test(part.media_url)) return `${where}URL gambar/video harus diawali https://`
    if (part.link_url && !/^https?:\/\/[^/\s]+/.test(part.link_url)) return `${where}Link tujuan harus diawali https:// atau http://`
  }
  if (!whole(p.width_percent, 20, 100)) return 'Ukuran harus 20 sampai 100 persen.'
  if (p.format === 'banner') {
    if (p.items.some((i) => youtubeId(i.media_url) || /\.(mp4|webm)$/i.test(i.media_url))) return 'Banner halaman hanya bisa gambar. Untuk video, pilih "Sebelum film".'
    if (usedColumns.value > 12) return `Total kolom ${usedColumns.value}, maksimal 12.`
    if (p.height_px !== null && !whole(p.height_px, 40, 800)) return 'Tinggi harus 40 sampai 800 piksel.'
    if (!p.paths.length) return 'Pilih minimal satu halaman.'
    const wrong = p.paths.find((path) => /\*/.test(path.replace(/\/\*$/, '')))
    return wrong ? `Alamat "${wrong}" salah: tanda * hanya boleh di akhir, contoh /movies/*` : ''
  }
  if (!p.pages.length) return 'Pilih minimal satu halaman.'
  if (p.duration_seconds !== null && !whole(p.duration_seconds, 3, 300)) return 'Durasi harus 3 sampai 300 detik.'
  if (p.skip_after_seconds !== null && !whole(p.skip_after_seconds, 0, 299)) return 'Waktu skip harus 0 sampai 299 detik.'
  if (p.duration_seconds !== null && p.skip_after_seconds !== null && p.skip_after_seconds >= p.duration_seconds) {
    return 'Tombol skip harus muncul sebelum iklan selesai.'
  }
  return ''
})

// --- Preview: the chosen pages, with a real example for "every page below" ones.
const exampleAnime = ref('')
async function findExampleAnime() {
  if (exampleAnime.value) return
  try {
    const { data } = await api.get<{ items: { slug: string }[] }[]>('/anime/home')
    exampleAnime.value = data[0]?.items[0]?.slug ?? ''
  } catch { /* the other pages can still be previewed */ }
}
const previewPages = computed(() => {
  const p = payload.value
  const examples: Record<string, string> = {
    '/movies/*': '/movies/550', '/tv/*': '/tv/1396', '/watch/*': '/watch/sintel',
    '/anime/*': exampleAnime.value && `/anime/${encodeURIComponent(exampleAnime.value)}`,
  }
  const paths = p?.format === 'banner' ? p.paths : (p?.pages ?? []).map((page) => ({ movie: '/movies/*', tv: '/tv/*', anime: '/anime/*', watch: '/watch/*' }[page]))
  const list = paths.map((path) => ({
    path: path.includes('*') ? examples[path] ?? '' : path,
    label: SITE_PAGES.find((s) => s.path === path)?.label ?? path,
  })).filter((s) => s.path && !s.path.startsWith('/admin'))
  return list.length ? list : [{ path: p?.format === 'preroll' ? '/movies/550' : '/', label: 'Contoh halaman' }]
})
/** Stands in for an image that is not chosen yet; equal heights whatever the column width. */
const placeholder = (text: string, span: number) => `data:image/svg+xml,${encodeURIComponent(`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${span * 80} 200"><rect width="100%" height="100%" fill="#7a0a1c"/><text x="50%" y="55%" fill="#fff" font-family="sans-serif" font-size="32" text-anchor="middle">${text}</text></svg>`)}`
/** null while a number is being typed and is not usable yet. */
const previewAd = computed<DraftAd | null>(() => {
  const p = payload.value
  if (!p || !(p.width_percent >= 20 && p.width_percent <= 100)) return null
  if (p.format === 'banner') {
    if (p.height_px !== null && !(p.height_px >= 40)) return null
    const items = p.items.map((item, i) => (item.media_url ? item : { ...item, media_url: placeholder(p.items.length > 1 ? `Kolom ${i + 1}` : 'Bannermu tampil di sini', item.span) }))
    return { id: 0, ...p, items, selected: column.value }
  }
  const media = p.media_url ? { media_url: p.media_url } : { media_url: placeholder('Iklanmu tampil di sini', 12), kind: 'image' as const }
  const duration = p.media_url ? p.duration_seconds : p.duration_seconds ?? 15
  return duration === null || duration >= 3 ? { id: 0, ...p, ...media, duration_seconds: duration } : null
})

const uploading = ref(false)
async function upload(event: Event) {
  const input = event.target as HTMLInputElement
  const file = input.files?.[0]
  input.value = ''
  if (!file || !form.value) return
  if (file.size > MAX_UPLOAD_MB * 1024 * 1024) return toast.error(`File terlalu besar, maksimal ${MAX_UPLOAD_MB} MB`)
  const banner = form.value.format === 'banner'
  const into = target.value
  uploading.value = true
  await run(async () => {
    const { data } = await api.admin<{ media_url: string; kind: 'image' | 'video' }>('POST', '/preroll/media', file)
    if (!banner) return void Object.assign(into ?? {}, data)
    if (data.kind === 'video') return toast.error('Banner halaman hanya bisa gambar. Untuk video, pilih "Sebelum film".')
    if (into) into.media_url = data.media_url
  })
  uploading.value = false
}

// A YouTube address can only be a video.
watch(() => form.value?.media_url, (url) => { if (form.value && url && youtubeId(url)) form.value.kind = 'video' })

/** Whether the browser can show an external file. A normal web page or a dead link cannot be shown. */
function canShow(url: string, kind: 'image' | 'video') {
  return new Promise<boolean>((resolve) => {
    const el = document.createElement(kind === 'video' ? 'video' : 'img')
    const timer = setTimeout(() => end(false), 10000)
    const end = (ok: boolean) => { clearTimeout(timer); el.removeAttribute('src'); resolve(ok) }
    el.addEventListener(kind === 'video' ? 'loadedmetadata' : 'load', () => end(true), { once: true })
    el.addEventListener('error', () => end(false), { once: true })
    if (el instanceof HTMLVideoElement) el.preload = 'metadata'
    el.src = url
  })
}
const NOT_PLAYABLE = 'Iklan tidak bisa diputar. Pakai link YouTube yang boleh disematkan, URL langsung ke file, atau unggah filenya.'

const save = () => run(async () => {
  if (!form.value || !payload.value || problem.value) return
  const kind = payload.value.format === 'banner' ? 'image' : payload.value.kind
  const urls = payload.value.format === 'banner' ? payload.value.items.map((i) => i.media_url) : [payload.value.media_url]
  const checks = urls.filter((url) => url && !url.startsWith('/') && !youtubeId(url)).map((url) => canShow(url, kind))
  if ((await Promise.all(checks)).includes(false)) return toast.error(NOT_PLAYABLE)
  const id = form.value.id
  await api.admin(id === null ? 'POST' : 'PUT', id === null ? '/preroll' : `/preroll/${id}`, payload.value)
  form.value = null
  toast.success('Iklan disimpan')
  await load()
})
const toggle = (ad: AdminAd) => run(async () => {
  const { id, ...rest } = ad
  await api.admin('PUT', `/preroll/${id}`, { ...rest, enabled: !ad.enabled })
  await load()
})
const remove = (ad: AdminAd) => {
  if (!window.confirm(`Hapus iklan "${ad.name}"?`)) return
  return run(async () => {
    await api.admin('DELETE', `/preroll/${ad.id}`)
    if (form.value?.id === ad.id) form.value = null
    await load()
  })
}

const pageNames = (ad: AdminAd) => (ad.format === 'banner'
  ? ad.paths.map((path) => SITE_PAGES.find((p) => p.path === path)?.label ?? path)
  : PAGES.filter((p) => ad.pages.includes(p.value)).map((p) => p.label)).join(', ')
const summary = (ad: AdminAd) => (ad.format === 'banner'
  ? `Banner halaman · ${ad.items.length > 1 ? `kolom ${ad.items.map((i) => i.span).join('+')} · ` : ''}${BANNER_POSITIONS.find((p) => p.value === ad.position)?.label}`
  : `Sebelum film · ${ad.kind === 'video' ? 'video' : 'gambar'} · ${timing(ad)}`)
const timing = (ad: Preroll) => [
  ad.duration_seconds === null ? 'sampai video selesai' : `${ad.duration_seconds} detik`,
  ad.skip_after_seconds === null ? 'tidak bisa di-skip' : `skip setelah ${ad.skip_after_seconds} detik`,
].join(' · ')

const field = 'w-full rounded-lg border border-white/10 bg-ink-800 px-3 py-2.5 text-base outline-none focus:border-crimson-500 disabled:opacity-50 md:text-sm'
const chip = (on: boolean) => ['cursor-pointer rounded-full border px-4 py-2 text-sm transition', on ? 'border-crimson-500 bg-crimson-600' : 'border-white/10 hover:border-crimson-500']
</script>

<template>
  <div class="mx-auto max-w-7xl px-4 py-8">
    <p v-if="view === 'loading'" class="text-sm text-zinc-500">Memuat…</p>

    <form v-else-if="view === 'login'" class="mx-auto mt-10 max-w-sm space-y-4" @submit.prevent="login">
      <h1 class="text-2xl font-bold">Login admin</h1>
      <label class="block text-sm text-zinc-400">
        Password
        <input v-model="password" type="password" required autocomplete="current-password" class="mt-1 text-white" :class="field" />
      </label>
      <p v-if="loginError" role="alert" class="text-sm text-crimson-400">{{ loginError }}</p>
      <button type="submit" :disabled="busy" class="w-full rounded-lg bg-crimson-600 py-3 text-sm font-semibold transition hover:bg-crimson-500 disabled:opacity-60">Masuk</button>
    </form>

    <template v-else>
      <div class="flex flex-wrap items-center justify-between gap-3">
        <h1 class="text-3xl font-bold">Iklan</h1>
        <div class="flex gap-2">
          <button type="button" class="rounded-md bg-crimson-600 px-4 py-2.5 text-sm font-semibold transition hover:bg-crimson-500" @click="edit()">Tambah iklan</button>
          <button type="button" class="rounded-md border border-white/15 px-4 py-2.5 text-sm transition hover:border-crimson-500" @click="logout">Keluar</button>
        </div>
      </div>
      <p class="mt-2 text-sm text-zinc-400">Kalau beberapa iklan aktif memakai halaman dan posisi yang sama, satu dipilih acak setiap kali halaman dibuka.</p>

      <EmptyState v-if="!ads.length && !form" class="mt-6" title="Belum ada iklan" description="Tambahkan banner halaman atau iklan sebelum film." />
      <ul class="mt-6 space-y-2">
        <li v-for="ad in ads" :key="ad.id" class="flex flex-wrap items-center gap-3 rounded-lg border border-white/10 bg-ink-800 px-4 py-3">
          <div class="min-w-0 flex-1 basis-60">
            <p class="truncate font-semibold">{{ ad.name }}</p>
            <p class="text-xs text-zinc-400">{{ summary(ad) }}</p>
            <p class="text-xs text-zinc-500">{{ pageNames(ad) }} · ukuran {{ ad.width_percent }}%</p>
          </div>
          <button type="button" role="switch" :aria-checked="ad.enabled" :aria-label="`Aktifkan ${ad.name}`" :disabled="busy" :class="chip(ad.enabled)" @click="toggle(ad)">{{ ad.enabled ? 'Aktif' : 'Nonaktif' }}</button>
          <button type="button" :aria-label="`Edit ${ad.name}`" class="rounded-md p-3 hover:bg-white/10" @click="edit(ad)"><Pencil class="h-4 w-4" /></button>
          <button type="button" :aria-label="`Hapus ${ad.name}`" :disabled="busy" class="rounded-md p-3 text-crimson-400 hover:bg-white/10" @click="remove(ad)"><Trash2 class="h-4 w-4" /></button>
        </li>
      </ul>

      <form v-if="form && target" ref="formEl" class="mt-8 grid scroll-mt-20 gap-6 rounded-xl border border-white/10 bg-ink-900 p-4 lg:grid-cols-[minmax(0,2fr)_minmax(0,4fr)]" @submit.prevent="save">
        <!-- The panel scrolls by itself, so the preview stays in view. -->
        <div class="flex min-w-0 flex-col gap-3 lg:sticky lg:top-20 lg:max-h-[calc(100vh-6rem)] lg:overflow-y-auto lg:pr-1">
        <h2 class="text-xl font-semibold">{{ form.id === null ? 'Iklan baru' : 'Edit iklan' }}</h2>
        <fieldset>
          <legend class="mb-2 text-sm font-semibold">Jenis iklan</legend>
          <div class="flex flex-wrap gap-2">
            <label v-for="t in [{ value: 'banner', label: 'Banner di halaman' }, { value: 'preroll', label: 'Sebelum film (di pemutar)' }] as const" :key="t.value" class="focus-within:ring-2 focus-within:ring-white/50" :class="chip(form.format === t.value)">
              <input v-model="form.format" type="radio" name="format" :value="t.value" class="sr-only" />{{ t.label }}
            </label>
          </div>
        </fieldset>
        <label class="block text-sm text-zinc-400">
          Nama (hanya terlihat oleh admin)
          <input v-model="form.name" maxlength="100" class="mt-1 text-white" :class="field" />
        </label>
        <details ref="contentSection" open class="group rounded-lg border border-white/10 bg-ink-950/40">
          <summary class="flex cursor-pointer list-none items-center justify-between px-4 py-3 font-semibold hover:bg-white/5">Isi iklan<ChevronDown class="h-4 w-4 transition group-open:rotate-180" /></summary>
          <div class="space-y-5 border-t border-white/10 p-4">
        <fieldset v-if="form.format === 'banner'" class="space-y-3">
          <legend class="mb-2 text-sm font-semibold">Grid kolom</legend>
          <div class="grid grid-cols-4 gap-2">
            <button v-for="g in GRIDS" :key="g.join()" type="button" :aria-pressed="g.join() === spans.join()" :aria-label="`Kolom ${g.join(' + ')}`" class="rounded-lg border p-2 text-xs transition" :class="g.join() === spans.join() ? 'border-crimson-500 bg-crimson-600/20' : 'border-white/10 hover:border-crimson-500'" @click="useGrid(g)">
              <span class="mb-1 grid grid-cols-12 gap-0.5"><span v-for="(n, i) in g" :key="i" class="h-5 rounded-sm bg-zinc-500" :style="{ gridColumn: `span ${n}` }" /></span>
              {{ g.join('+') }}
            </button>
          </div>
          <template v-if="form.items.length > 1">
            <div class="grid grid-cols-12 gap-1" role="tablist" aria-label="Pilih kolom">
              <button v-for="(item, i) in form.items" :key="i" type="button" role="tab" :aria-selected="column === i" class="min-w-0 truncate rounded-md border px-1 py-2 text-xs transition" :class="column === i ? 'border-sky-400 bg-sky-400/20' : 'border-white/10 hover:border-sky-400'" :style="{ gridColumn: `span ${item.span}` }" @click="column = i">{{ i + 1 }}{{ item.media_url ? ' ✓' : '' }}</button>
            </div>
            <label class="flex flex-wrap items-center gap-2 text-sm">
              Lebar kolom {{ column + 1 }}
              <select v-model.number="form.items[column]!.span" :class="field" class="!w-24"><option v-for="n in 12" :key="n" :value="n">col-{{ n }}</option></select>
              <span class="text-xs" :class="usedColumns > 12 ? 'text-amber-400' : 'text-zinc-500'">terpakai {{ usedColumns }} dari 12</span>
            </label>
            <label class="flex items-center gap-2 text-sm"><input v-model="form.stackOnPhone" type="checkbox" class="h-4 w-4 accent-crimson-500" /> Di HP, susun ke bawah</label>
            <p class="text-xs text-zinc-500">Kolom tanpa gambar dibiarkan kosong di situs.</p>
          </template>
        </fieldset>
        <fieldset class="space-y-3">
          <legend class="mb-2 text-sm font-semibold">{{ form.format === 'banner' ? (form.items.length > 1 ? `Gambar kolom ${column + 1}` : 'Gambar') : 'Gambar atau video' }}</legend>
          <label class="inline-flex cursor-pointer items-center rounded-md border border-white/15 px-4 py-2.5 text-sm transition focus-within:border-crimson-500 hover:border-crimson-500">
            {{ uploading ? 'Mengunggah…' : 'Unggah file' }}
            <input type="file" class="sr-only" :disabled="busy" accept="image/jpeg,image/png,image/gif,image/webp,video/mp4,video/webm" @change="upload" />
          </label>
          <p v-if="form.format === 'banner'" class="text-xs text-zinc-500">JPG, PNG, GIF, atau WebP, maksimal {{ MAX_UPLOAD_MB }} MB.</p>
          <p v-else class="text-xs text-zinc-500">JPG, PNG, GIF, WebP, MP4, atau WebM, maksimal {{ MAX_UPLOAD_MB }} MB. Untuk iPhone, pakai MP4 (H.264).</p>
          <p v-if="target.media_url.startsWith('/')" class="text-sm text-zinc-300">
            File terunggah ({{ form.kind === 'video' ? 'video' : 'gambar' }}).
            <button type="button" class="underline" @click="target.media_url = ''">Ganti dengan URL</button>
          </p>
          <div v-else class="flex flex-col gap-2 sm:flex-row">
            <input v-model.trim="target.media_url" type="url" :placeholder="form.format === 'banner' ? 'atau https://… ke gambar' : 'atau link YouTube / https://… ke file'" aria-label="URL gambar atau video" :class="field" />
            <select v-if="form.format === 'preroll'" v-model="form.kind" aria-label="Jenis iklan" :class="field" class="sm:max-w-40">
              <option value="image">Gambar</option>
              <option value="video">Video</option>
            </select>
          </div>
        </fieldset>
        <label class="block text-sm text-zinc-400">
          Link tujuan saat iklan diklik (opsional)
          <input v-model.trim="target.link_url" type="url" placeholder="https://…" class="mt-1 text-white" :class="field" />
        </label>
          </div>
        </details>
        <details class="group rounded-lg border border-white/10 bg-ink-950/40">
          <summary class="flex cursor-pointer list-none items-center justify-between px-4 py-3 font-semibold hover:bg-white/5">Halaman<ChevronDown class="h-4 w-4 transition group-open:rotate-180" /></summary>
          <div class="space-y-5 border-t border-white/10 p-4">
        <fieldset v-if="form.format === 'banner'" class="space-y-3">
          <legend class="mb-2 text-sm font-semibold">Tampil di halaman</legend>
          <div class="flex flex-wrap gap-2">
            <label v-for="p in SITE_PAGES" :key="p.path" class="focus-within:ring-2 focus-within:ring-white/50" :class="chip(form.paths.includes(p.path))">
              <input v-model="form.paths" type="checkbox" :value="p.path" class="sr-only" />{{ p.label }}
            </label>
          </div>
          <button type="button" class="text-sm underline" @click="form.paths = form.paths.length === SITE_PAGES.length ? [] : SITE_PAGES.map((p) => p.path)">
            {{ form.paths.length === SITE_PAGES.length ? 'Kosongkan pilihan' : 'Pilih semua halaman' }}
          </button>
          <label class="block text-sm text-zinc-400">
            Halaman custom (opsional, satu alamat per baris)
            <textarea v-model="form.customPaths" rows="3" placeholder="/movies/550&#10;https://geflix.my.id/anime/nama-anime" class="mt-1 text-white" :class="field" />
          </label>
        </fieldset>
        <fieldset v-else>
          <legend class="mb-2 text-sm font-semibold">Tampil sebelum film di</legend>
          <div class="flex flex-wrap gap-2">
            <label v-for="p in PAGES" :key="p.value" class="focus-within:ring-2 focus-within:ring-white/50" :class="chip(form.pages.includes(p.value))">
              <input v-model="form.pages" type="checkbox" :value="p.value" class="sr-only" />{{ p.label }}
            </label>
          </div>
        </fieldset>
          </div>
        </details>
        <details class="group rounded-lg border border-white/10 bg-ink-950/40">
          <summary class="flex cursor-pointer list-none items-center justify-between px-4 py-3 font-semibold hover:bg-white/5">Posisi &amp; ukuran<ChevronDown class="h-4 w-4 transition group-open:rotate-180" /></summary>
          <div class="space-y-5 border-t border-white/10 p-4">
        <div class="grid gap-6 sm:grid-cols-2 lg:grid-cols-1">
          <fieldset>
            <legend class="mb-2 text-sm font-semibold">Lebar (% dari {{ form.format === 'banner' ? 'halaman' : 'pemutar' }})</legend>
            <div class="flex flex-wrap gap-2">
              <button v-for="s in SIZES" :key="s.value" type="button" :aria-pressed="form.width_percent === s.value" :class="chip(form.width_percent === s.value)" @click="form.width_percent = s.value">{{ s.label }}</button>
            </div>
            <div class="mt-3 flex items-center gap-3">
              <input v-model.number="form.width_percent" type="range" min="20" max="100" aria-label="Geser lebar" class="min-w-0 flex-1 accent-crimson-500" />
              <input v-model.number="form.width_percent" type="number" min="20" max="100" aria-label="Lebar dalam persen" :class="field" class="!w-20" />
            </div>
          </fieldset>
          <fieldset v-if="form.format === 'banner'" class="space-y-2">
            <legend class="mb-2 text-sm font-semibold">Tinggi</legend>
            <label class="flex items-center gap-2 text-sm"><input v-model="form.fixedHeight" type="checkbox" class="h-4 w-4 accent-crimson-500" /> Atur sendiri (piksel)</label>
            <div v-if="form.fixedHeight" class="flex items-center gap-3">
              <input v-model.number="form.height" type="range" min="40" max="800" step="10" aria-label="Geser tinggi" class="min-w-0 flex-1 accent-crimson-500" />
              <input v-model.number="form.height" type="number" min="40" max="800" aria-label="Tinggi dalam piksel" :class="field" class="!w-20" />
            </div>
            <p class="text-xs text-zinc-500">{{ form.fixedHeight ? 'Tepi gambar bisa terpotong agar pas.' : 'Mengikuti bentuk asli gambar.' }}</p>
          </fieldset>
          <fieldset v-if="form.format === 'banner'">
            <legend class="mb-2 text-sm font-semibold">Sisi</legend>
            <div class="flex flex-wrap gap-2">
              <label v-for="a in [{ value: 'left', label: 'Kiri' }, { value: 'center', label: 'Tengah' }, { value: 'right', label: 'Kanan' }] as const" :key="a.value" class="focus-within:ring-2 focus-within:ring-white/50" :class="chip(form.align === a.value)">
                <input v-model="form.align" type="radio" name="align" :value="a.value" class="sr-only" />{{ a.label }}
              </label>
            </div>
            <p v-if="form.width_percent === 100" class="mt-2 text-xs text-zinc-500">Terlihat bedanya kalau lebarnya di bawah 100%.</p>
          </fieldset>
          <label v-if="form.format === 'banner'" class="block text-sm font-semibold">
            Posisi di halaman
            <select v-model="form.bannerPosition" class="mt-2 font-normal" :class="field">
              <option v-for="p in BANNER_POSITIONS" :key="p.value" :value="p.value">{{ p.label }}</option>
            </select>
            <span class="mt-1 block text-xs font-normal text-zinc-500">{{ BANNER_POSITIONS.find((p) => p.value === form?.bannerPosition)?.hint }}</span>
          </label>
          <label v-else class="block text-sm font-semibold">
            Posisi di dalam pemutar
            <select v-model="form.position" class="mt-2 font-normal" :class="field">
              <option value="top">Atas</option>
              <option value="center">Tengah</option>
              <option value="bottom">Bawah</option>
            </select>
          </label>

        </div>
          </div>
        </details>
        <details v-if="form.format === 'preroll'" class="group rounded-lg border border-white/10 bg-ink-950/40">
          <summary class="flex cursor-pointer list-none items-center justify-between px-4 py-3 font-semibold hover:bg-white/5">Durasi &amp; skip<ChevronDown class="h-4 w-4 transition group-open:rotate-180" /></summary>
          <div class="space-y-5 border-t border-white/10 p-4">
        <div class="grid gap-6 sm:grid-cols-2 lg:grid-cols-1">
          <fieldset class="space-y-2">
            <legend class="mb-2 text-sm font-semibold">Durasi iklan (detik)</legend>
            <label v-if="form.kind === 'video'" class="flex items-center gap-2 text-sm"><input v-model="form.untilEnd" type="checkbox" class="h-4 w-4 accent-crimson-500" /> Sampai video selesai</label>
            <input v-if="form.kind === 'image' || !form.untilEnd" v-model.number="form.duration" type="number" min="3" max="300" aria-label="Durasi dalam detik" :class="field" />
          </fieldset>
          <fieldset class="space-y-2">
            <legend class="mb-2 text-sm font-semibold">Tombol skip</legend>
            <label class="flex items-center gap-2 text-sm"><input v-model="form.skippable" type="checkbox" class="h-4 w-4 accent-crimson-500" /> Iklan bisa di-skip</label>
            <label v-if="form.skippable" class="block text-sm text-zinc-400">
              Muncul setelah (detik)
              <input v-model.number="form.skipAfter" type="number" min="0" max="299" class="mt-1 text-white" :class="field" />
            </label>
          </fieldset>
        </div>
          </div>
        </details>
        <label class="flex items-center gap-2 text-sm"><input v-model="form.enabled" type="checkbox" class="h-4 w-4 accent-crimson-500" /> Iklan aktif</label>
        <div class="flex flex-wrap items-center gap-3 sticky bottom-0 mt-auto border-t border-white/10 bg-ink-900 py-3">
          <button type="submit" :disabled="busy || !!problem" class="rounded-md bg-crimson-600 px-6 py-3 text-sm font-semibold transition enabled:hover:bg-crimson-500 disabled:opacity-50">Simpan</button>
          <button type="button" class="px-3 py-3 text-sm text-zinc-400 hover:text-white" @click="form = null">Batal</button>
          <p v-if="problem" class="text-sm text-amber-400" aria-live="polite">{{ problem }}</p>
        </div>
        </div>

        <div class="min-w-0"><AdPreview class="lg:sticky lg:top-20" :ad="previewAd" :pages="previewPages" @select="selectColumn" /></div>
      </form>
    </template>
  </div>
</template>
