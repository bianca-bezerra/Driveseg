

export type ReservationResponse = Reservation[]

export type ReservationRequest = {
  vehicle: number,
  start_time: string,
  end_time: string,
  destination: string,
  purpose: string,
}

export type ReservationStatus = 'pending' | 'approved' | 'in_progress' | 'completed' | 'cancelled'

export type Reservation = {
  id: number
  vehicle: number
  vehicle_id: number
  vehicle_name: string
  driver: number
  driver_id: number
  driver_name: string
  start_time: string
  end_time: string
  destination: string
  purpose: string
  status: ReservationStatus
  approved: boolean
  approved_by: number | null
  approved_at: string | null
  rejection_reason: string | null
  created_at: string
  updated_at: string
  google_calendar_event_id: string | null
}

export interface ReservationStats {
  total: number
  active: number
  pending: number
  approved: number
}