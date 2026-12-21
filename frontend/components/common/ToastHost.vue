<script setup lang="ts">
const { toasts, dismiss } = useToast()
const tone = { success: 'border-emerald-500/50', error: 'border-crimson-500/60', info: 'border-white/20' } as const
</script>

<template>
  <div class="pointer-events-none fixed bottom-4 right-4 z-50 flex w-80 max-w-[calc(100vw-2rem)] flex-col gap-2" aria-live="polite">
    <TransitionGroup name="toast">
      <div v-for="t in toasts" :key="t.id" class="pointer-events-auto flex items-start justify-between gap-3 rounded-lg border bg-ink-800 px-4 py-3 text-sm shadow-xl" :class="tone[t.kind]">
        <span>{{ t.message }}</span>
        <button type="button" class="text-zinc-500 hover:text-white" aria-label="Dismiss" @click="dismiss(t.id)">×</button>
      </div>
    </TransitionGroup>
  </div>
</template>

<style scoped>
.toast-enter-active, .toast-leave-active { transition: all 0.25s ease; }
.toast-enter-from, .toast-leave-to { opacity: 0; transform: translateY(8px); }
</style>
