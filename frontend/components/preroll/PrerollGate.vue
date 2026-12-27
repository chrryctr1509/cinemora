<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import PrerollPlayer from '~/components/preroll/PrerollPlayer.vue'
import type { PrerollAd, PrerollPage } from '~/types/preroll'

/** Plays the page's ad by itself, then shows its slot (the film). Give it a :key per film or episode. */
const props = defineProps<{ page: PrerollPage }>()

const api = useApi()
const { draft, isPreview, show, failed } = useAdPreview()
const preview = ref(false)
const state = ref<'waiting' | 'ad' | 'film'>('waiting')
const ad = ref<PrerollAd | null>(null)
const box = ref<HTMLElement | null>(null)
let observer: IntersectionObserver | undefined
let left = false

// In the browser only: each visit picks its own ad. Any failure goes straight to the film.
onMounted(async () => {
  if (isPreview()) {
    preview.value = true
    watch(draft, showDraft, { immediate: true })
    return
  }
  try {
    ad.value = (await api.get<PrerollAd | null>('/preroll', { page: props.page }, { timeout: 4000 })).data
  } catch {
    ad.value = null
  }
  if (left) return
  if (!ad.value) { state.value = 'film'; return }
  // The anime player sits further down the page: its ad must not play unseen.
  observer = new IntersectionObserver((entries) => {
    if (!entries.some((e) => e.isIntersecting)) return
    observer?.disconnect()
    state.value = 'ad'
  }, { threshold: 0.3 })
  if (box.value) observer.observe(box.value)
})
// Size and position change in place; anything else starts the ad again.
const playKey = computed(() => {
  const { position: _p, width_percent: _w, ...rest } = ad.value ?? {}
  return JSON.stringify(rest)
})
function showDraft() {
  const before = playKey.value
  ad.value = draft.value?.format === 'preroll' ? draft.value : null
  if (!ad.value) state.value = 'waiting'
  else if (playKey.value !== before) {
    state.value = 'ad'
    show(box.value)
  }
}
function done(played: boolean) {
  // The preview never opens the film itself.
  state.value = preview.value ? 'waiting' : 'film'
  if (!played) failed()
}
onBeforeUnmount(() => {
  left = true
  observer?.disconnect()
})
</script>

<template>
  <slot v-if="state === 'film'" :ad-shown="ad !== null" />
  <div v-else ref="box" class="flex aspect-video items-center justify-center w-full overflow-hidden rounded-xl bg-black ring-1 ring-white/10">
    <PrerollPlayer v-if="state === 'ad' && ad" :key="playKey" :ad="ad" :quiet="preview" @done="done" />
    <p v-else-if="preview" class="text-zinc-500">Film dimulai di sini</p>
  </div>
</template>
