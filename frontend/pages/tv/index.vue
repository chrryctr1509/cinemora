<script setup lang="ts">
useHead({ title: 'TV Series — GEFLIX' })
</script>

<template>
  <div class="mx-auto max-w-7xl px-4 py-8">
    <h1 class="text-3xl font-bold">Popular TV Series</h1>
    <PageBanner position="middle" />
    <FilmBrowser class="mt-6" path="/tv/popular" empty-title="No series found" />
  </div>
</template>
