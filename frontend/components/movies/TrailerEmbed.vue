<script setup lang="ts">
import { Play } from 'lucide-vue-next'

// Click-to-load: avoids pulling YouTube's heavy iframe until the user asks for it.
const props = defineProps<{ videoKey: string; title: string }>()
const playing = ref(false)
watch(() => props.videoKey, () => (playing.value = false))
</script>

<template>
  <div class="relative aspect-video overflow-hidden rounded-xl bg-black ring-1 ring-white/10">
    <iframe
      v-if="playing"
      class="absolute inset-0 h-full w-full"
      :src="`https://www.youtube-nocookie.com/embed/${videoKey}?autoplay=1&rel=0`"
      :title="`${title} trailer`"
      allow="autoplay; encrypted-media; picture-in-picture"
      allowfullscreen
    />
    <button v-else type="button" class="group absolute inset-0 flex items-center justify-center" :aria-label="`Play ${title} trailer`" @click="playing = true">
      <img :src="`https://i.ytimg.com/vi/${videoKey}/hqdefault.jpg`" alt="" loading="lazy" class="absolute inset-0 h-full w-full object-cover opacity-70 transition group-hover:opacity-90" />
      <span class="relative flex h-16 w-16 items-center justify-center rounded-full bg-crimson-600 shadow-lg transition group-hover:scale-110"><Play class="h-7 w-7 fill-white" /></span>
    </button>
  </div>
</template>
