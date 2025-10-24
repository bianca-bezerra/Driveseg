export type Reservation = {
  id: number,
  vehicle: number,
  vehicle_info: string,
  driver: number,
  driver_name: string,
  start_time: string,
  end_time: string,
  destination: string,
  approved: true,
  status: string,
  status_display: string,
  created_at: string,
  duration_hours: number,
  distance_traveled: number,
  google_calendar_event_id: string
}

export type ReservationResponse = Reservation[]

export type ReservationRequest = {
  vehicle_id: number,
  driver_id: number,
  start_time: string,
  end_time: string,
  destination: string,
  purpose: string,
  approved: boolean,
  status: string
}
