<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { ExternalLink, RotateCcw } from 'lucide-vue-next'
import type { LibraryItem } from '~/types/film'
import { posterUrl } from '~/utils/image'

defineProps<{ item: LibraryItem; autoplay?: boolean }>()

const video = ref<HTMLVideoElement | null>(null)
const failed = ref(false)

// The server-rendered <video> can fail before Vue attaches its error listeners.
onMounted(() => {
  const v = video.value
  if (v && (v.error || v.networkState === HTMLMediaElement.NETWORK_NO_SOURCE)) failed.value = true
})

function retry() {
  failed.value = false
  video.value?.load()
}
</script>

<template>
  <div>
    <div class="relative aspect-video overflow-hidden rounded-xl bg-black ring-1 ring-white/10">
      <!-- playsinline keeps iPhone from forcing fullscreen as soon as playback starts. -->
      <video
        v-if="item.media_url"
        ref="video"
        :poster="posterUrl(item.poster_path, 'w780') ?? undefined"
        class="h-full w-full"
        controls
        :autoplay="autoplay"
        playsinline
        webkit-playsinline
        x-webkit-airplay="allow"
        preload="metadata"
        :aria-label="`${item.title} (full movie)`"
        @error="failed = true"
        @loadeddata="failed = false"
        @playing="failed = false"
      >
        <!-- Our own copy starts in a moment; archive.org can take 30 seconds, so it is only the fallback. -->
        <source :src="`/media/${item.slug}.mp4`" type="video/mp4" />
        <source :src="item.media_url" @error="failed = true" />
      </video>
      <iframe
        v-else-if="item.embed_url"
        :src="autoplay ? `${item.embed_url}&autoplay=1` : item.embed_url"
        :title="`${item.title} (full movie)`"
        class="h-full w-full"
        allow="autoplay; fullscreen; picture-in-picture; encrypted-media"
        allowfullscreen
        webkitallowfullscreen
        referrerpolicy="strict-origin-when-cross-origin"
      />
      <div v-if="failed" role="alert" class="absolute inset-0 flex flex-col items-center justify-center gap-3 bg-black/90 p-4 text-center">
        <p class="text-sm text-zinc-300">Video gagal dimuat. Periksa koneksi, lalu coba lagi.</p>
        <button type="button" class="inline-flex min-h-11 items-center gap-2 rounded-md bg-crimson-600 px-5 text-sm font-semibold" @click="retry">
          <RotateCcw class="h-4 w-4" /> Coba lagi
        </button>
      </div>
    </div>
    <a :href="item.source_url" target="_blank" rel="noopener noreferrer" class="mt-2 inline-flex min-h-11 items-center gap-2 text-sm text-zinc-400 hover:text-white">
      <ExternalLink class="h-4 w-4" /> Tidak bisa diputar? Buka di {{ item.source.provider === 'youtube' ? 'YouTube' : 'Internet Archive' }}
    </a>
  </div>
</template>
