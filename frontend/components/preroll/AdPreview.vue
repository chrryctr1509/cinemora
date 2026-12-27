<script setup lang="ts">
import type { DraftAd } from '~/types/preroll'

/** The real page, scaled down, with the unsaved ad on it. */
const props = defineProps<{ ad: DraftAd | null; pages: { path: string; label: string }[] }>()
const emit = defineEmits<{ select: [column: number] }>()

const DEVICES = { desktop: { label: 'Desktop', width: 1280, height: 860 }, phone: { label: 'HP', width: 390, height: 760 } }
const device = ref<keyof typeof DEVICES>('desktop')
const chosen = ref('')
const page = computed(() => props.pages.find((p) => p.path === chosen.value) ?? props.pages[0])
const failed = ref(false)

const box = ref<HTMLElement | null>(null)
const frame = ref<HTMLIFrameElement | null>(null)
const { width: boxWidth } = useElementSize(box)
const size = computed(() => DEVICES[device.value])
const scale = computed(() => Math.min(1, boxWidth.value / size.value.width))

let runs = 0
function send(replay = false) {
  if (!props.ad) return
  failed.value = false
  if (replay) runs++
  // A plain copy: reactive objects cannot be posted.
  frame.value?.contentWindow?.postMessage({ geflixDraft: { ...JSON.parse(JSON.stringify(props.ad)), run: runs } }, window.location.origin)
}
watchDebounced(() => JSON.stringify(props.ad), () => send(), { debounce: 150 })
useEventListener('message', (event: MessageEvent) => {
  if (event.origin !== window.location.origin || event.source !== frame.value?.contentWindow) return
  if (event.data?.geflixPreview === 'ready') send()
  if (event.data?.geflixPreview === 'failed') failed.value = true
  if (event.data?.geflixPreview === 'select') emit('select', Number(event.data.column))
})
</script>

<template>
  <section aria-label="Pratinjau">
    <div class="mb-3 flex flex-wrap items-center gap-2">
      <select v-if="page" :value="page.path" aria-label="Halaman pratinjau" class="min-w-0 flex-1 rounded-lg border border-white/10 bg-ink-800 px-3 py-2.5 text-sm outline-none focus:border-crimson-500" @change="chosen = ($event.target as HTMLSelectElement).value">
        <option v-for="p in pages" :key="p.path" :value="p.path">{{ p.label }}</option>
      </select>
      <button v-for="(d, key) in DEVICES" :key="key" type="button" :aria-pressed="device === key" class="rounded-lg border px-3 py-2.5 text-sm transition" :class="device === key ? 'border-crimson-500 bg-crimson-600' : 'border-white/10 hover:border-crimson-500'" @click="device = key">{{ d.label }}</button>
      <button v-if="ad?.format === 'preroll'" type="button" class="rounded-lg border border-white/10 px-3 py-2.5 text-sm transition hover:border-crimson-500" @click="send(true)">Ulangi iklan</button>
    </div>
    <div ref="box" class="overflow-hidden rounded-xl bg-ink-950 ring-1 ring-white/15" :style="{ height: `${size.height * scale}px` }">
      <iframe
        v-if="page"
        :key="page.path"
        ref="frame"
        :name="PREVIEW_FRAME"
        :src="page.path"
        title="Pratinjau halaman"
        class="origin-top-left border-0"
        allow="autoplay; encrypted-media"
        :style="{ width: `${size.width}px`, height: `${size.height}px`, transform: `scale(${scale})`, marginLeft: `${Math.max(0, (boxWidth - size.width * scale) / 2)}px` }"
      />
    </div>
    <p v-if="failed" role="alert" class="mt-2 text-sm text-crimson-400">Gambar atau video ini tidak bisa ditampilkan. Coba file atau alamat lain.</p>
    <p class="mt-2 text-xs text-zinc-500">Ini halaman asli situsmu dengan iklan yang belum disimpan. Bisa digulir; klik kolom banner untuk mengaturnya. Pengunjung belum melihatnya sampai kamu menekan Simpan.</p>
  </section>
</template>
