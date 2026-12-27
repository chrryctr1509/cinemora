<script setup lang="ts">
useHead({ title: 'About & Credits — GEFLIX' })
</script>

<template>
  <div class="mx-auto max-w-3xl px-4 py-12">
    <h1 class="text-3xl font-bold">About &amp; Credits</h1>

    <section class="mt-8">
      <h2 class="text-xl font-semibold">About GEFLIX</h2>
      <p class="mt-2 leading-relaxed text-zinc-300">
        GEFLIX is a personal, non-commercial movie discovery project. It lets you browse trending and popular
        movies and TV series, search by title, and watch a small library of Creative Commons and public-domain films.
      </p>
    </section>

    <PageBanner position="middle" />

    <section class="mt-8 rounded-xl border border-white/10 bg-ink-800 p-6">
      <h2 class="text-xl font-semibold">Film data</h2>
      <p class="mt-2 text-sm leading-relaxed text-zinc-300">
        Film and TV data and posters originate from
        <a href="https://www.themoviedb.org" target="_blank" rel="noopener noreferrer" class="text-crimson-400 underline">The Movie Database (TMDB)</a>.
        GEFLIX is not endorsed or certified by TMDB.
      </p>
      <p class="mt-2 text-sm leading-relaxed text-zinc-300">
        Anime data and posters are retrieved through Yanz API. GEFLIX does not stream anime; its pages link to official services.
      </p>
    </section>

    <section class="mt-8">
      <h2 class="text-xl font-semibold">Free to Watch</h2>
      <p class="mt-2 text-sm leading-relaxed text-zinc-300">
        Full films come from official YouTube channels and the Internet Archive. The license and source are
        shown on each film's page. GEFLIX only hosts copies of public domain films.
      </p>
    </section>
  </div>
</template>
