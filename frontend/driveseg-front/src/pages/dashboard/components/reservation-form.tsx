"use client"

import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Button } from "@/components/ui/button"
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select"
import { useEffect } from "react"
import { useQuery, type UseMutationResult } from "@tanstack/react-query"
import { getCar } from "@/routes/cars"
import { Loader2 } from "lucide-react"
import type { Car } from "@/types/cars.types"
import type { Reservation, ReservationRequest } from "@/types/reservation-types"
import { useForm, Controller } from "react-hook-form"
import { zodResolver } from "@hookform/resolvers/zod"
import { reservationSchema } from "@/schemas/reservation-schema"

interface ReservationFormProps {
  open: boolean
  onClose: () => void
  reservationCreationMutation: UseMutationResult<
    Reservation,
    any,
    ReservationRequest,
    unknown
  >
  isLoading?: boolean
}

export function ReservationForm({
  open,
  onClose,
  reservationCreationMutation,
  isLoading,
}: ReservationFormProps) {
  const {
    handleSubmit,
    register,
    control,
    reset,
    formState: { errors },
  } = useForm<ReservationRequest>({
    resolver: zodResolver(reservationSchema),
    defaultValues: {
      vehicle: undefined,
      start_time: "",
      end_time: "",
      destination: "",
      purpose: "",
    },
  })

  const { data: carsData, isLoading: loadingCars } = useQuery({
    queryKey: ["cars"],
    queryFn: getCar,
    enabled: open,
  })

  const availableCars = carsData?.filter((car: Car) => car.available) || []

  useEffect(() => {
    if (open) reset()
  }, [open, reset])

  const onSubmit = (data: ReservationRequest) => {
    const formattedData = {
      vehicle: data.vehicle,
      start_time: new Date(data.start_time).toISOString(),
      end_time: new Date(data.end_time).toISOString(),
      destination: data.destination,
      purpose: data.purpose || "",
    }

    console.log("Criando reserva:", formattedData)
    reservationCreationMutation.mutate(formattedData)
  }

  return (
    <Dialog open={open} onOpenChange={onClose}>
      <DialogContent className="sm:max-w-[500px]">
        <DialogHeader>
          <DialogTitle>Nova Reserva</DialogTitle>
        </DialogHeader>

        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4 mt-2">

          <div className="space-y-2">
            <Label htmlFor="vehicle">Veículo</Label>
            {loadingCars ? (
              <div className="flex items-center justify-center py-8">
                <Loader2 className="h-6 w-6 animate-spin text-muted-foreground" />
                <span className="ml-2 text-sm text-muted-foreground">
                  Carregando veículos...
                </span>
              </div>
            ) : (
              <Controller
                control={control}
                name="vehicle"
                render={({ field }) => (
                  <Select
                    value={field.value}
                    onValueChange={field.onChange}
                  >
                    <SelectTrigger>
                      <SelectValue placeholder="Selecione um veículo" />
                    </SelectTrigger>
                    <SelectContent>
                      {availableCars.length === 0 ? (
                        <div className="p-2 text-sm text-muted-foreground text-center">
                          Nenhum veículo disponível
                        </div>
                      ) : (
                        availableCars.map((car: Car) => (
                          <SelectItem
                            key={car.id}
                            value={car.id.toString()}
                          >
                            <div className="flex flex-col">
                              <span className="font-medium">
                                {car.plate} - {car.model}
                              </span>
                              <span className="text-xs text-muted-foreground">
                                {car.year} • {car.color}
                              </span>
                            </div>
                          </SelectItem>
                        ))
                      )}
                    </SelectContent>
                  </Select>
                )}
              />
            )}
            {errors.vehicle && (
              <p className="text-sm text-red-600">
                {errors.vehicle.message || "Selecione um veículo"}
              </p>
            )}
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div className="space-y-2">
              <Label htmlFor="start_time">Data/Hora Início</Label>
              <Input
                {...register("start_time")}
                type="datetime-local"
              />
              {errors.start_time && (
                <p className="text-sm text-red-600">
                  {errors.start_time.message}
                </p>
              )}
            </div>

            <div className="space-y-2">
              <Label htmlFor="end_time">Data/Hora Fim</Label>
              <Input
                {...register("end_time")}
                type="datetime-local"
              />
              {errors.end_time && (
                <p className="text-sm text-red-600">
                  {errors.end_time.message}
                </p>
              )}
            </div>
          </div>

          <div className="space-y-2">
            <Label htmlFor="destination">Destino</Label>
            <Input
              {...register("destination")}
              placeholder="Ex: Campus Central, Reitoria, etc."
            />
            {errors.destination && (
              <p className="text-sm text-red-600">
                {errors.destination.message}
              </p>
            )}
          </div>

          <div className="space-y-2">
            <Label htmlFor="purpose">Finalidade (opcional)</Label>
            <Input
              {...register("purpose")}
              placeholder="Ex: Reunião, transporte de equipamentos, etc."
            />
          </div>

          <div className="flex gap-2 pt-4">
            <Button
              type="button"
              variant="outline"
              onClick={onClose}
              className="flex-1"
              disabled={isLoading}
            >
              Cancelar
            </Button>
            <Button
              type="submit"
              className="flex-1"
              disabled={isLoading || loadingCars}
            >
              {isLoading ? (
                <>
                  <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                  Criando...
                </>
              ) : (
                "Criar Reserva"
              )}
            </Button>
          </div>
        </form>
      </DialogContent>
    </Dialog>
  )
}
