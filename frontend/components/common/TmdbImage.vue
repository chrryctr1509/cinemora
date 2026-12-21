<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { Film } from 'lucide-vue-next'

const props = withDefaults(defineProps<{ src: string | null; alt: string; eager?: boolean }>(), { eager: false })
const failed = ref(false)
watch(() => props.src, () => (failed.value = false))
const showImage = computed(() => !!props.src && !failed.value)
</script>

<template>
  <img
    v-if="showImage"
    :src="src!"
    :alt="alt"
    :loading="eager ? 'eager' : 'lazy'"
    decoding="async"
    class="h-full w-full object-cover"
    @error="failed = true"
  />
  <div v-else role="img" :aria-label="alt" class="flex h-full w-full items-center justify-center bg-ink-700 text-zinc-600">
    <Film class="h-1/4 w-1/4 min-h-6 min-w-6" />
  </div>
</template>
