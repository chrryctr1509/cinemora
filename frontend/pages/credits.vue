<script setup lang="ts">
useHead({ title: 'About & Credits — CINEMORA' })
</script>

<template>
  <div class="mx-auto max-w-3xl px-4 py-12">
    <h1 class="text-3xl font-bold">About &amp; Credits</h1>

    <section class="mt-8">
      <h2 class="text-xl font-semibold">About CINEMORA</h2>
      <p class="mt-2 leading-relaxed text-zinc-300">
        CINEMORA is a personal, non-commercial movie discovery project. It lets you browse trending and popular
        movies and TV series, search by title, and watch a small library of free films.
      </p>
    </section>

    <section class="mt-8 rounded-xl border border-white/10 bg-ink-800 p-6">
      <h2 class="text-xl font-semibold">Film data</h2>
      <p class="mt-2 text-sm leading-relaxed text-zinc-300">
        Film and TV metadata is retrieved through
        <a href="https://www.yanzapi.my.id" target="_blank" rel="noopener noreferrer" class="text-crimson-400 underline">Yanz API</a>.
        The data and posters originate from
        <a href="https://www.themoviedb.org" target="_blank" rel="noopener noreferrer" class="text-crimson-400 underline">The Movie Database (TMDB)</a>.
        CINEMORA is not endorsed or certified by TMDB.
      </p>
    </section>

    <section class="mt-8">
      <h2 class="text-xl font-semibold">Free to Watch</h2>
      <p class="mt-2 text-sm leading-relaxed text-zinc-300">
        Big Buck Bunny, Sintel and Tears of Steel
        (<a href="https://creativecommons.org/licenses/by/3.0/" target="_blank" rel="noopener noreferrer" class="text-crimson-400 underline">CC BY 3.0</a>)
        and Elephants Dream
        (<a href="https://creativecommons.org/licenses/by/2.5/" target="_blank" rel="noopener noreferrer" class="text-crimson-400 underline">CC BY 2.5</a>)
        are © <a href="https://studio.blender.org/films/" target="_blank" rel="noopener noreferrer" class="text-crimson-400 underline">Blender Foundation</a>.
        CINEMORA does not host any video.
      </p>
    </section>
  </div>
</template>
