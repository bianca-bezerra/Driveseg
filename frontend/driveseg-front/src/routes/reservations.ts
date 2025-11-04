import api from "@/config/api"
import type { Reservation, ReservationRequest, ReservationResponse } from "@/types/reservation-types"

export async function postReservation(reservationData: ReservationRequest): Promise<Reservation> {
  const { data } = await api.post('reservations/', reservationData)
  return data
}


export async function getReservations(): Promise<ReservationResponse> {
  const { data } = await api.get('reservations/')
  console.log(data)
  return data
}

async function handleReservationRequest(
  id: number,
  method: 'get' | 'delete'
): Promise<Reservation> {
  const { data } = await api[method](`reservations/${id}/`);
  console.log(data);
  return data;
}

export const getReservation = (id: number) =>
  handleReservationRequest(id, 'get');

export const deleteReservation = (id: number) =>
  handleReservationRequest(id, 'delete');


export async function editReservation(id: number, payload: ReservationRequest) {
  const { data } = await api.put(`reservations/${id}/`, payload)
  return data
}

export async function approveReservation(id: number) {
  const { data } = await api.post(`reservations/${id}/approve/`)
  return data
}

export async function rejectReservation(id: number, reason: string): Promise<Reservation> {
  const { data } = await api.post(`reservations/${id}/reject/`, { reason })
  return data
}

export async function cancelReservation(id: number): Promise<Reservation> {
  const { data } = await api.delete(`reservations/${id}/`)
  return data
}