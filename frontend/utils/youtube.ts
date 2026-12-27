/** The video ID of a YouTube watch, share, shorts or embed address; null for anything else. */
export function youtubeId(url: string): string | null {
  let u: URL
  try { u = new URL(url) } catch { return null }
  const host = u.hostname.replace(/^(www|m|music)\./, '')
  const parts = u.pathname.split('/')
  let id: string | null | undefined
  if (host === 'youtu.be') id = parts[1]
  else if (host === 'youtube.com' || host === 'youtube-nocookie.com') {
    id = parts[1] === 'watch' ? u.searchParams.get('v') : ['shorts', 'embed', 'live'].includes(parts[1] ?? '') ? parts[2] : null
  }
  return id && /^[\w-]{11}$/.test(id) ? id : null
}
