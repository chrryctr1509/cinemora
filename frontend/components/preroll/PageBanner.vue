<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { X } from 'lucide-vue-next'
import type { BannerItem, BannerPosition } from '~/types/preroll'

/** The page's row of image ads at one position; renders nothing without one. */
const props = defineProps<{ position: BannerPosition }>()

const { banners, close } = useBanners()
const { draft, isPreview, select, show, failed } = useAdPreview()
const base = String(useRuntimeConfig().public.apiBase).replace(/\/$/, '')
const banner = computed(() => banners.value.find((b) => b.position === props.position))
const src = (item: BannerItem) => (item.media_url.startsWith('/') ? base + item.media_url : item.media_url)
const popup = computed(() => props.position === 'popup')
const closable = computed(() => popup.value || props.position === 'sticky')
const root = ref<HTMLElement | null>(null)

const layout = computed(() => ({
  popup: 'm-auto w-full max-w-5xl bg-transparent p-4 backdrop:bg-black/80 open:flex',
  sticky: 'pointer-events-none fixed inset-x-0 bottom-0 z-40 mx-auto flex max-w-7xl px-4 pb-2',
  top: 'mx-auto flex w-full max-w-7xl px-4 pt-4',
  middle: 'mx-auto flex w-full max-w-7xl px-4 py-4',
  bottom: 'mx-auto flex w-full max-w-7xl px-4 pb-6',
}[props.position]))
const align = computed(() => ({ left: 'justify-start', center: 'justify-center', right: 'justify-end' }[banner.value?.align ?? 'center']))
const height = computed(() => ({ popup: 'max-h-[80vh]', sticky: 'max-h-[25vh]' } as Record<string, string>)[props.position] ?? 'max-h-[60vh]')

const broken = ref<string[]>([])
const visible = (item: BannerItem) => item.media_url !== '' && !broken.value.includes(item.media_url)
let shown = false
watch(() => banner.value?.id, () => { shown = false; broken.value = [] })

// Opened only once there is something to see.
function onLoad() {
  if (shown) return
  shown = true
  if (popup.value) (root.value as HTMLDialogElement | null)?.showModal?.()
  else if (isPreview() && !closable.value) show(root.value)
}
function onError(item: BannerItem) {
  failed()
  broken.value.push(item.media_url)
  if (!banner.value?.items.some(visible)) banners.value = banners.value.filter((b) => b !== banner.value)
}
function onClick(event: Event, column: number) {
  if (!isPreview()) return
  event.preventDefault()
  select(column)
}
function dismiss() {
  if (banner.value) close(banner.value.id)
}
</script>

<template>
  <component
    :is="popup ? 'dialog' : 'aside'"
    v-if="banner"
    :key="banner.id"
    ref="root"
    aria-label="Iklan"
    :class="[layout, align]"
    @close="dismiss"
    @click.self="popup && dismiss()"
  >
    <!-- A small percentage would be unreadable on a phone, hence the minimum. -->
    <div class="pointer-events-auto relative min-w-[min(100%,16rem)]" :style="{ width: `${banner.width_percent}%` }">
      <div class="grid grid-cols-12 gap-3">
        <component
          :is="item.link_url && visible(item) ? 'a' : 'div'"
          v-for="(item, i) in banner.items"
          :key="i"
          v-bind="item.link_url && visible(item) ? { href: item.link_url, target: '_blank', rel: 'noopener noreferrer sponsored', 'aria-label': 'Buka situs pengiklan' } : {}"
          class="block min-w-0 [grid-column:var(--span)]"
          :class="[
            banner.stack_on_phone && 'max-sm:!col-span-full',
            banner.stack_on_phone && !visible(item) && 'max-sm:hidden',
            draft && banner.items.length > 1 && draft.selected === i && 'rounded-lg outline outline-4 outline-offset-2 outline-sky-400',
          ]"
          :style="{ '--span': `span ${item.span} / span ${item.span}` }"
          @click="onClick($event, i)"
        >
          <img v-if="visible(item)" :src="src(item)" alt="Iklan" class="block w-full rounded-lg" :class="[height, banner.height_px ? 'object-cover' : 'object-contain']" :style="{ height: banner.height_px ? `${banner.height_px}px` : undefined }" @load="onLoad" @error="onError(item)" />
        </component>
      </div>
      <span class="pointer-events-none absolute left-1.5 top-1.5 rounded bg-black/70 px-1.5 py-0.5 text-[10px] text-white">Iklan</span>
      <button v-if="closable" type="button" aria-label="Tutup iklan" class="absolute right-1 top-1 rounded-full border border-white/30 bg-black/80 p-2.5 text-white transition hover:border-white" @click="dismiss">
        <X class="h-4 w-4" />
      </button>
    </div>
  </component>
</template>
