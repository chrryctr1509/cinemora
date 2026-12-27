<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { ChevronLeft, ChevronRight, Pause, Play, Star } from 'lucide-vue-next'
import FilmImage from '~/components/common/FilmImage.vue'
import { formatRating } from '~/utils/format'
import type { HeroSlide } from '~/utils/hero'

const props = defineProps<{ slides: HeroSlide[] }>()

const INTERVAL_MS = 6000
const current = ref(0)
const stopped = ref(false) // chosen by the user, or by their reduced-motion setting
const held = ref(false) // temporary, while hovering or focusing
const many = computed(() => props.slides.length > 1)
let timer: ReturnType<typeof setInterval> | undefined
let touch: { x: number; y: number } | null = null

function restart() {
  clearInterval(timer)
  timer = setInterval(() => {
    if (many.value && !stopped.value && !held.value && !document.hidden) current.value = (current.value + 1) % props.slides.length
  }, INTERVAL_MS)
}
function go(index: number) {
  current.value = (index + props.slides.length) % props.slides.length
  restart() // a slide picked by hand gets its full time
}
function touchStart(e: TouchEvent) {
  touch = { x: e.touches[0]!.clientX, y: e.touches[0]!.clientY }
}
function touchEnd(e: TouchEvent) {
  if (!touch || !many.value) return
  const dx = e.changedTouches[0]!.clientX - touch.x
  const dy = e.changedTouches[0]!.clientY - touch.y
  touch = null
  if (Math.abs(dx) > 45 && Math.abs(dx) > Math.abs(dy)) go(current.value + (dx < 0 ? 1 : -1))
}

onMounted(() => {
  stopped.value = window.matchMedia?.('(prefers-reduced-motion: reduce)').matches ?? false
  restart()
})
onBeforeUnmount(() => clearInterval(timer))
</script>

<template>
  <section
    class="relative h-[min(78vh,640px)] min-h-[500px] w-full overflow-hidden bg-ink-950"
    aria-roledescription="carousel"
    aria-label="Featured titles"
    @mouseenter="held = true"
    @mouseleave="held = false"
    @focusin="held = true"
    @focusout="held = false"
    @touchstart.passive="touchStart"
    @touchend.passive="touchEnd"
  >
    <div
      v-for="(slide, i) in slides"
      :key="slide.key"
      class="absolute inset-0 transition-opacity duration-700 motion-reduce:transition-none"
      :class="i === current ? 'z-10 opacity-100' : 'z-0 opacity-0'"
      role="group"
      aria-roledescription="slide"
      :aria-label="`${i + 1} of ${slides.length}`"
      :inert="i !== current"
    >
      <!-- Only portrait posters exist: blurred as the backdrop, sharp and uncropped beside the text. -->
      <div class="absolute inset-0 scale-110 opacity-60 blur-2xl" aria-hidden="true"><FilmImage :src="slide.backdrop" alt="" eager /></div>
      <div class="absolute inset-0 bg-gradient-to-t from-ink-950 via-ink-950/50 to-ink-950/20" />
      <div class="absolute inset-0 bg-gradient-to-r from-ink-950/80 to-transparent" />

      <div class="relative mx-auto flex h-full max-w-7xl flex-col items-start justify-end gap-5 px-4 pb-20 pt-6 md:flex-row-reverse md:items-center md:justify-between md:gap-12 md:px-20 md:pb-16">
        <div class="aspect-[2/3] min-h-0 w-32 shrink overflow-hidden rounded-xl shadow-2xl ring-1 ring-white/15 md:w-64 md:shrink-0 lg:w-72">
          <FilmImage :src="slide.poster" :alt="slide.title" eager />
        </div>
        <div class="w-full min-w-0 max-w-2xl shrink-0 md:w-auto md:flex-1 md:shrink">
          <span class="mb-2 inline-block rounded bg-crimson-600 px-2 py-0.5 text-xs font-semibold uppercase tracking-wide">{{ slide.type }}</span>
          <h2 class="line-clamp-2 break-words pb-1 text-3xl font-bold leading-tight md:text-5xl md:leading-tight">{{ slide.title }}</h2>
          <div class="mt-3 flex flex-wrap items-center gap-x-4 gap-y-1 text-sm text-zinc-200">
            <span v-if="slide.rating" class="inline-flex items-center gap-1"><Star class="h-4 w-4 fill-amber-400 text-amber-400" />{{ formatRating(slide.rating) }}</span>
            <span v-if="slide.released">{{ slide.released }}</span>
            <span v-if="slide.genres.length">{{ slide.genres.slice(0, 3).join(', ') }}</span>
          </div>
          <p v-if="slide.overview" class="mt-3 line-clamp-2 text-sm leading-relaxed text-zinc-300 md:line-clamp-3 md:text-base">{{ slide.overview }}</p>
          <NuxtLink :to="slide.href" class="mt-5 inline-flex items-center gap-2 rounded-md bg-crimson-600 px-6 py-3 text-sm font-semibold transition hover:bg-crimson-500">
            <Play class="h-4 w-4 fill-current" /> Watch
          </NuxtLink>
        </div>
      </div>
    </div>

    <template v-if="many">
      <button type="button" aria-label="Previous slide" class="absolute left-4 top-1/2 z-20 hidden h-11 w-11 -translate-y-1/2 items-center justify-center rounded-full bg-ink-950/60 ring-1 ring-white/20 transition hover:bg-crimson-600 md:flex" @click="go(current - 1)"><ChevronLeft class="h-5 w-5" /></button>
      <button type="button" aria-label="Next slide" class="absolute right-4 top-1/2 z-20 hidden h-11 w-11 -translate-y-1/2 items-center justify-center rounded-full bg-ink-950/60 ring-1 ring-white/20 transition hover:bg-crimson-600 md:flex" @click="go(current + 1)"><ChevronRight class="h-5 w-5" /></button>
      <div class="absolute inset-x-0 bottom-4 z-20 flex items-center justify-center">
        <button v-for="(slide, i) in slides" :key="slide.key" type="button" :aria-label="`Show ${slide.title}`" :aria-current="i === current" class="group flex h-10 items-center px-1.5" @click="go(i)">
          <span class="block h-1.5 rounded-full transition-all" :class="i === current ? 'w-8 bg-crimson-500' : 'w-4 bg-white/40 group-hover:bg-white/70'" />
        </button>
        <button type="button" :aria-label="stopped ? 'Play slideshow' : 'Pause slideshow'" class="ml-1 flex h-10 w-10 items-center justify-center text-zinc-300 hover:text-white" @click="stopped = !stopped">
          <component :is="stopped ? Play : Pause" class="h-4 w-4" />
        </button>
      </div>
    </template>
  </section>
</template>
