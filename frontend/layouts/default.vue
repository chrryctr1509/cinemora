<template>
  <div class="flex min-h-screen flex-col">
    <AppNavbar />
    <main class="flex-1"><slot /></main>
    <footer class="border-t border-white/10 py-6 text-center text-xs text-zinc-500">
      CINEMORA · This product uses the TMDB API but is not endorsed or certified by TMDB. ·
      <NuxtLink to="/credits" class="underline hover:text-zinc-300">About &amp; Credits</NuxtLink>
    </footer>
    <ToastHost />
  </div>
</template>
