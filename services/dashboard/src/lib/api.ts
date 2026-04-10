const API_URL = process.env.NEXT_PUBLIC_API_URL ?? 'http://localhost:8000/api/v1'

export async function fetchApi<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_URL}${path}`, {
    headers: { 'Content-Type': 'application/json', ...options?.headers },
    cache: 'no-store',
    ...options,
  })
  if (!res.ok) throw new Error(`API error: ${res.status}`)
  return res.json()
}

// Types
export interface SensorReading {
  id: number
  station_id: string
  temperature: number
  humidity: number
  co2: number | null
  wind_speed: number | null
  smoke_level: number | null
  latitude: number | null
  longitude: number | null
  recorded_at: string
  created_at: string
}

export interface Alert {
  id: number
  station_id: string
  level: 'low' | 'medium' | 'high' | 'critical'
  fire_risk_score: number | null
  source: string
  message: string | null
  temperature: number | null
  humidity: number | null
  co2: number | null
  wind_speed: number | null
  latitude: number | null
  longitude: number | null
  acknowledged: number
  created_at: string
}

export interface AlertStats {
  total: number
  critical: number
  high: number
  medium: number
  pending_acknowledgement: number
}

// API calls
export const getSensorData = (limit = 100) => fetchApi<SensorReading[]>(`/sensors/data?limit=${limit}`)
export const getAlerts = (limit = 50) => fetchApi<Alert[]>(`/alerts/?limit=${limit}`)
export const getAlertStats = () => fetchApi<AlertStats>('/alerts/stats')
export const acknowledgeAlert = (id: number) =>
  fetchApi(`/alerts/${id}/acknowledge`, { method: 'PATCH' })
