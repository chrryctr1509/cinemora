<script setup lang="ts">
const logoOk = ref(true)
const logoSrc = "/tmdb-logo.svg" // optional official logo; drop the file into public/
useHead({ title: 'About & Credits — CINEMORA' })
</script>

<template>
  <div class="mx-auto max-w-3xl px-4 py-12">
    <h1 class="text-3xl font-bold">About &amp; Credits</h1>

    <section class="mt-8">
      <h2 class="text-xl font-semibold">About CINEMORA</h2>
      <p class="mt-2 leading-relaxed text-zinc-300">
        CINEMORA is a personal, non-commercial movie discovery project. It lets you browse trending, popular,
        top-rated and upcoming movies, search and filter by genre, year and rating, and view cast, crew and trailers.
        It does not host or stream any movies.
      </p>
    </section>

    <section class="mt-8 rounded-xl border border-white/10 bg-ink-800 p-6">
      <h2 class="text-xl font-semibold">Data provided by TMDB</h2>
      <div class="mt-4 flex flex-col gap-4 sm:flex-row sm:items-center">
        <a href="https://www.themoviedb.org" target="_blank" rel="noopener noreferrer" class="shrink-0">
          <img v-if="logoOk" :src="logoSrc" alt="TMDB logo" class="h-6 w-auto" @error="logoOk = false" />
          <span v-else class="font-semibold text-crimson-400">TMDB</span>
        </a>
        <p class="text-sm leading-relaxed text-zinc-300">
          This product uses the TMDB API but is not endorsed or certified by TMDB.
          All movie, TV series and person metadata and images come from
          <a href="https://www.themoviedb.org" target="_blank" rel="noopener noreferrer" class="text-crimson-400 underline">The Movie Database (TMDB)</a>.
        </p>
      </div>
    </section>

    <section class="mt-8">
      <h2 class="text-xl font-semibold">Streaming availability</h2>
      <p class="mt-2 text-sm leading-relaxed text-zinc-300">
        "Where to Watch" data is provided by
        <a href="https://www.justwatch.com" target="_blank" rel="noopener noreferrer" class="text-crimson-400 underline">JustWatch</a>
        via TMDB. CINEMORA links to legal services only and does not host or stream any video.
      </p>
    </section>

    <section class="mt-8">
      <h2 class="text-xl font-semibold">Trailers</h2>
      <p class="mt-2 text-sm leading-relaxed text-zinc-300">Trailers are embedded from YouTube through its official player.</p>
    </section>
  </div>
</template>
