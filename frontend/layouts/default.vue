<script setup lang="ts">
const route = useRoute()
const { banners, load } = useBanners()
const { draft, isPreview, listen } = useAdPreview()
onMounted(() => {
  watch(() => route.path, load, { immediate: true })
  if (!isPreview()) return
  watch(draft, (ad) => { banners.value = ad?.format === 'banner' ? [ad] : [] })
  listen()
})
</script>

<template>
  <div class="flex min-h-screen flex-col">
    <AppNavbar />
    <PageBanner position="top" />
    <main class="flex-1"><slot /></main>
    <PageBanner position="bottom" />
    <footer class="border-t border-white/10 py-6 text-center text-xs text-zinc-500">
      GEFLIX · Film data from TMDB. ·
      <NuxtLink to="/credits" class="underline hover:text-zinc-300">About &amp; Credits</NuxtLink>
    </footer>
    <PageBanner position="sticky" />
    <PageBanner position="popup" />
    <ToastHost />
  </div>
</template>
