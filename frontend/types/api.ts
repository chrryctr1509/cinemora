export interface ApiResponse<T> {
  success: true
  message: string
  data: T
  meta: Record<string, unknown>
}

export interface ApiError {
  success: false
  message: string
  error: { code: string }
}

export interface HealthStatus {
  status: 'ok' | 'degraded'
  database: 'up' | 'down'
  redis: 'up' | 'down'
  tmdb_configured: boolean
}
