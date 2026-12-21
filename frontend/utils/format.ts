export function formatYear(date: string | null | undefined): string {
  return date && date.length >= 4 ? date.slice(0, 4) : ''
}

export function formatDate(date: string | null | undefined): string {
  if (!date) return 'TBA'
  const d = new Date(`${date}T00:00:00Z`)
  if (Number.isNaN(d.getTime())) return 'TBA'
  return d.toLocaleDateString('en-US', { year: 'numeric', month: 'long', day: 'numeric', timeZone: 'UTC' })
}

export function formatRuntime(minutes: number | null | undefined): string {
  if (!minutes || minutes <= 0) return ''
  const h = Math.floor(minutes / 60)
  const m = minutes % 60
  return h ? `${h}h ${m}m` : `${m}m`
}

export function formatRating(value: number | null | undefined): string {
  return value && value > 0 ? value.toFixed(1) : 'NR'
}
