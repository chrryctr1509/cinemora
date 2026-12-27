<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { VolumeX } from 'lucide-vue-next'
import type { PrerollAd } from '~/types/preroll'
import { youtubeId } from '~/utils/youtube'

/** Plays one ad and emits `done` exactly once: finished, skipped, or broken. */
const props = defineProps<{ ad: PrerollAd; quiet?: boolean }>()
const emit = defineEmits<{ done: [played: boolean] }>()

const TICK_MS = 250
// An ad that makes no progress for this long never holds up the film.
const STALL_MS = 8000
const YOUTUBE = 'https://www.youtube-nocookie.com'

const base = String(useRuntimeConfig().public.apiBase).replace(/\/$/, '')
const src = computed(() => (props.ad.media_url.startsWith('/') ? base + props.ad.media_url : props.ad.media_url))

const youtube = computed(() => (props.ad.kind === 'video' ? youtubeId(props.ad.media_url) : null))
// Browsers refuse sound until the visitor has clicked somewhere on the site.
const startMuted = props.quiet || !navigator.userActivation?.hasBeenActive
const muted = ref(false)
const youtubeSrc = computed(() => `${YOUTUBE}/embed/${youtube.value}?${new URLSearchParams({
  autoplay: '1', mute: startMuted ? '1' : '0', controls: '0', disablekb: '1', enablejsapi: '1', fs: '0', playsinline: '1', rel: '0', origin: window.location.origin,
})}`)

const frame = ref<HTMLIFrameElement | null>(null)
const video = ref<HTMLVideoElement | null>(null)
const imageReady = ref(false)
const seconds = ref(0) // of the ad actually shown, so buffering does not count
const length = ref<number | null>(props.ad.duration_seconds)
let stalledMs = 0
let youtubeTime = 0
let finished = false
let timer: ReturnType<typeof setInterval> | undefined

const skippable = computed(() => props.ad.skip_after_seconds !== null)
const untilSkip = computed(() => Math.max(0, Math.ceil((props.ad.skip_after_seconds ?? 0) - seconds.value)))
const remaining = computed(() => (length.value === null ? null : Math.max(0, Math.ceil(length.value - seconds.value))))

function finish(played = true) {
  if (finished) return
  finished = true
  clearInterval(timer)
  emit('done', played)
}

function skip() {
  if (skippable.value && untilSkip.value === 0) finish()
}

async function play() {
  const v = video.value
  if (!v) return
  if (props.quiet && stalledMs === 0 && seconds.value === 0) v.muted = muted.value = true
  try {
    await v.play()
  } catch {
    // Sound refused by the browser: play silently. If that fails too, the stall check ends the ad.
    v.muted = muted.value = true
    v.play().catch(() => {})
  }
}

function unmute() {
  muted.value = false
  if (video.value) video.value.muted = false
  commandYoutube('unMute')
  commandYoutube('playVideo')
}

function onMetadata() {
  setLength(video.value?.duration)
}

function setLength(real: number | undefined) {
  if (real && Number.isFinite(real)) length.value = Math.min(real, props.ad.duration_seconds ?? real)
}

// YouTube reports its progress by message once it has been sent "listening".
const tellYoutube = (message: object) => frame.value?.contentWindow?.postMessage(JSON.stringify(message), YOUTUBE)
const commandYoutube = (func: string) => tellYoutube({ event: 'command', func, args: [] })

function onMessage(event: MessageEvent) {
  if (event.origin !== YOUTUBE || event.source !== frame.value?.contentWindow || typeof event.data !== 'string') return
  let message: { event?: string; info?: { currentTime?: number; duration?: number; playerState?: number } | null }
  try { message = JSON.parse(event.data) } catch { return }
  if (message.event === 'onError') return finish(false) // removed, private, or embedding not allowed
  const info = message.info
  if (!info || typeof info !== 'object') return
  if (typeof info.currentTime === 'number') youtubeTime = info.currentTime
  setLength(info.duration)
  if (info.playerState === 0) finish()
}

function tick() {
  if (document.hidden) return // e.g. the visitor opened the advertiser's page
  const before = seconds.value
  if (youtube.value) {
    seconds.value = Math.max(before, youtubeTime)
    if (before === 0) tellYoutube({ event: 'listening', id: 1, channel: 'widget' })
    // Sound refused by the browser: play silently.
    if (stalledMs === 3000) { muted.value = true; commandYoutube('mute'); commandYoutube('playVideo') }
  } else if (props.ad.kind === 'video') {
    seconds.value = Math.max(before, video.value?.currentTime ?? 0)
    if (video.value?.paused && !video.value.ended) play()
  } else if (imageReady.value) {
    seconds.value += TICK_MS / 1000
  }
  stalledMs = seconds.value > before ? 0 : stalledMs + TICK_MS
  if (length.value !== null && seconds.value >= length.value) finish()
  else if (stalledMs >= STALL_MS) finish(seconds.value > 0)
}

onMounted(() => {
  if (youtube.value) muted.value = startMuted
  play()
  window.addEventListener('message', onMessage)
  timer = setInterval(tick, TICK_MS)
})
onBeforeUnmount(() => {
  clearInterval(timer)
  window.removeEventListener('message', onMessage)
})
</script>

<template>
  <div
    class="relative flex h-full w-full justify-center overflow-hidden bg-black [container-type:size]"
    :class="{ top: 'items-start', center: 'items-center', bottom: 'items-end' }[ad.position]"
    role="region"
    aria-label="Iklan"
  >
    <component
      :is="ad.link_url ? 'a' : 'div'"
      v-bind="ad.link_url ? { href: ad.link_url, target: '_blank', rel: 'noopener noreferrer sponsored', 'aria-label': 'Buka situs pengiklan' } : {}"
      class="block"
      :style="{ width: `${ad.width_percent}%` }"
    >
      <!-- Clicks belong to the advertiser's link, as with the other formats. -->
      <iframe
        v-if="youtube"
        ref="frame"
        :src="youtubeSrc"
        title="Video iklan"
        class="pointer-events-none block aspect-video max-h-[100cqh] w-full"
        allow="autoplay; encrypted-media"
        referrerpolicy="strict-origin-when-cross-origin"
      />
      <video
        v-else-if="ad.kind === 'video'"
        ref="video"
        :src="src"
        class="block max-h-[100cqh] w-full object-contain"
        playsinline
        webkit-playsinline
        disablepictureinpicture
        preload="auto"
        @loadedmetadata="onMetadata"
        @ended="finish()"
        @error="finish(false)"
      />
      <img v-else :src="src" alt="Iklan" class="block max-h-[100cqh] w-full object-contain" @load="imageReady = true" @error="finish(false)" />
    </component>

    <span class="pointer-events-none absolute left-2 top-2 rounded bg-black/70 px-2 py-1 text-xs text-white">
      Iklan<template v-if="remaining !== null"> · {{ remaining }} dtk</template>
    </span>
    <button
      v-if="muted"
      type="button"
      class="absolute bottom-3 left-3 inline-flex min-h-11 items-center gap-2 rounded-md border border-white/30 bg-black/80 px-4 text-sm text-white transition hover:border-white"
      @click="unmute"
    >
      <VolumeX class="h-4 w-4" /> Nyalakan suara
    </button>
    <button
      v-if="skippable"
      type="button"
      class="absolute bottom-3 right-3 min-h-11 rounded-md border border-white/30 bg-black/80 px-4 text-sm font-semibold text-white transition enabled:hover:border-white disabled:text-zinc-300"
      :disabled="untilSkip > 0"
      @click="skip"
    >
      {{ untilSkip > 0 ? `Lewati dalam ${untilSkip}` : 'Lewati iklan ›' }}
    </button>
    <span v-else class="pointer-events-none absolute bottom-3 right-3 rounded bg-black/70 px-3 py-2 text-xs text-zinc-300">
      Film dimulai setelah iklan
    </span>
  </div>
</template>
