export type CarRequest = {
  plate: string,
  model: string,
  year: number,
  available: boolean
  color: string
}

export type Car = {
  id: number,
  plate: string,
  model: string,
  year: number,
  available: boolean,
  is_currently_available: boolean,
  total_reservations: number
  color: string
}

export type CarResponse = Car[]