import api from "@/config/api"
import type { Car, CarRequest, CarResponse } from "@/types/cars.types"


export async function postCar(carData: CarRequest): Promise<Car> {
  const { data } = await api.post('cars/', carData)
  return data
}

export async function getCar(): Promise<CarResponse> {
  const { data } = await api.get('cars/')
  console.log(data)
  return data
}


async function handleCarRequest(
  id: number,
  method: 'get' | 'delete'
): Promise<Car> {
  const { data } = await api[method](`cars/${id}/`);
  console.log(data);
  return data;
}

export const getReservation = (id: number) =>
  handleCarRequest(id, 'get');

export const deleteReservation = (id: number) =>
  handleCarRequest(id, 'delete');
