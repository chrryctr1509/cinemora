<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref } from 'vue'
import { ChevronLeft, ChevronRight } from 'lucide-vue-next'

/** Horizontal card row: swipe on touch, arrow buttons on desktop, no visible scrollbar. */
defineProps<{ label: string }>()

const track = ref<HTMLElement | null>(null)
const canPrev = ref(false)
const canNext = ref(false)
let resize: ResizeObserver | undefined
let mutation: MutationObserver | undefined

function update() {
  const el = track.value
  if (!el) return
  canPrev.value = el.scrollLeft > 4
  canNext.value = el.scrollLeft + el.clientWidth < el.scrollWidth - 4
}
function move(direction: 1 | -1) {
  const el = track.value
  el?.scrollBy({ left: direction * el.clientWidth * 0.8, behavior: 'smooth' })
}

onMounted(() => {
  update()
  resize = new ResizeObserver(update)
  resize.observe(track.value!)
  mutation = new MutationObserver(update) // cards replace the skeletons
  mutation.observe(track.value!, { childList: true })
})
onBeforeUnmount(() => { resize?.disconnect(); mutation?.disconnect() })
</script>

<template>
  <div class="relative -mx-4">
    <!-- overflow-x also clips vertically, so the padding leaves room for the card hover lift and glow. -->
    <div ref="track" role="group" :aria-label="label" class="no-scrollbar -mb-6 -mt-3 flex snap-x scroll-px-4 gap-4 overflow-x-auto overscroll-x-contain px-4 pb-8 pt-3" @scroll.passive="update">
      <slot />
    </div>
    <button v-show="canPrev" type="button" :aria-label="`Scroll ${label} back`" class="absolute left-1 top-[40%] z-10 hidden h-11 w-11 -translate-y-1/2 items-center justify-center rounded-full bg-ink-900/90 text-white shadow-lg ring-1 ring-white/15 transition hover:bg-crimson-600 md:flex" @click="move(-1)">
      <ChevronLeft class="h-5 w-5" />
    </button>
    <button v-show="canNext" type="button" :aria-label="`Scroll ${label} forward`" class="absolute right-1 top-[40%] z-10 hidden h-11 w-11 -translate-y-1/2 items-center justify-center rounded-full bg-ink-900/90 text-white shadow-lg ring-1 ring-white/15 transition hover:bg-crimson-600 md:flex" @click="move(1)">
      <ChevronRight class="h-5 w-5" />
    </button>
  </div>
</template>
