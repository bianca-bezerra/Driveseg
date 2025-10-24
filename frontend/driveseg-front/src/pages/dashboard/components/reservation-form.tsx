"use client"

import { Dialog, DialogContent, DialogHeader, DialogTitle } from "@/components/ui/dialog"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Button } from "@/components/ui/button"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import { useState, useEffect } from "react"
import { useQuery } from "@tanstack/react-query"
import { getCar } from "@/routes/cars"
import { Loader2 } from "lucide-react"
import type { Car } from "@/types/cars.types"

interface ReservationFormProps {
  open: boolean
  onClose: () => void
  onSubmit: (data: any) => void
  isLoading?: boolean
}

export function ReservationForm({ open, onClose, onSubmit, isLoading }: ReservationFormProps) {
  const [formData, setFormData] = useState({
    vehicle_id: "",
    start_time: "",
    end_time: "",
    destination: "",
    purpose: "",
  })

  const { data: carsData, isLoading: loadingCars } = useQuery({
    queryKey: ["cars"],
    queryFn: getCar,
    enabled: open,
  })

  const availableCars = carsData?.filter((car: Car) => car.available) || []

  useEffect(() => {
    if (open) {
      setFormData({
        vehicle_id: "",
        start_time: "",
        end_time: "",
        destination: "",
        purpose: "",
      })
    }
  }, [open])

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const { name, value } = e.target
    setFormData((prev) => ({ ...prev, [name]: value }))
  }

  const handleSelectChange = (value: string) => {
    setFormData((prev) => ({ ...prev, vehicle_id: value }))
  }

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()

    const formattedData = {
      vehicle_id: parseInt(formData.vehicle_id),
      start_time: new Date(formData.start_time).toISOString(),
      end_time: new Date(formData.end_time).toISOString(),
      destination: formData.destination,
      purpose: formData.purpose,
    }

    onSubmit(formattedData)
  }

  return (
    <Dialog open={open} onOpenChange={onClose}>
      <DialogContent className="sm:max-w-[500px]">
        <DialogHeader>
          <DialogTitle>Nova Reserva</DialogTitle>
        </DialogHeader>

        <form onSubmit={handleSubmit} className="space-y-4 mt-2">
          <div className="space-y-2">
            <Label htmlFor="vehicle_id">Veículo</Label>
            {loadingCars ? (
              <div className="flex items-center justify-center py-8">
                <Loader2 className="h-6 w-6 animate-spin text-muted-foreground" />
                <span className="ml-2 text-sm text-muted-foreground">Carregando veículos...</span>
              </div>
            ) : (
              <Select
                value={formData.vehicle_id}
                onValueChange={handleSelectChange}
                required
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
                      <SelectItem key={car.id} value={car.id.toString()}>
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
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div className="space-y-2">
              <Label htmlFor="start_time">Data/Hora Início</Label>
              <Input
                id="start_time"
                name="start_time"
                type="datetime-local"
                value={formData.start_time}
                onChange={handleChange}
                required
              />
            </div>

            <div className="space-y-2">
              <Label htmlFor="end_time">Data/Hora Fim</Label>
              <Input
                id="end_time"
                name="end_time"
                type="datetime-local"
                value={formData.end_time}
                onChange={handleChange}
                required
              />
            </div>
          </div>

          <div className="space-y-2">
            <Label htmlFor="destination">Destino</Label>
            <Input
              id="destination"
              name="destination"
              value={formData.destination}
              onChange={handleChange}
              placeholder="Ex: Campus Central, Reitoria, etc."
              required
            />
          </div>

          <div className="space-y-2">
            <Label htmlFor="purpose">Finalidade (opcional)</Label>
            <Input
              id="purpose"
              name="purpose"
              value={formData.purpose}
              onChange={handleChange}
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
            <Button type="submit" className="flex-1" disabled={isLoading || loadingCars}>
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