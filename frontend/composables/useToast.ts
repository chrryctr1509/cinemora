export interface Toast { id: number; kind: 'success' | 'error' | 'info'; message: string }

export function useToast() {
  const toasts = useState<Toast[]>('toasts', () => [])
  const seq = useState('toast-seq', () => 0)

  function push(kind: Toast['kind'], message: string, ms = 4000) {
    const id = ++seq.value
    toasts.value.push({ id, kind, message })
    if (import.meta.client) setTimeout(() => dismiss(id), ms)
  }
  function dismiss(id: number) {
    toasts.value = toasts.value.filter((t) => t.id !== id)
  }
  return {
    toasts,
    dismiss,
    success: (m: string) => push('success', m),
    error: (m: string) => push('error', m),
    info: (m: string) => push('info', m),
  }
}
