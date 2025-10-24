"use client"

import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Dialog, DialogContent, DialogHeader, DialogTitle } from "@/components/ui/dialog"
import { useState, useEffect } from "react"
import { Loader2 } from "lucide-react"

interface CarFormProps {
  open: boolean
  onClose: () => void
  onSubmit: (data: any) => void
  isLoading?: boolean
}

export function CarForm({ open, onClose, onSubmit, isLoading }: CarFormProps) {
  const [formData, setFormData] = useState({
    plate: "",
    model: "",
    color: "",
    year: "",
  })

  useEffect(() => {
    if (open) {
      setFormData({
        plate: "",
        model: "",
        color: "",
        year: "",
      })
    }
  }, [open])

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const { name, value } = e.target
    setFormData((prev) => ({ ...prev, [name]: value }))
  }

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()

    const formattedData = {
      plate: formData.plate.toUpperCase(),
      model: formData.model,
      color: formData.color,
      year: parseInt(formData.year),
      available: true,
    }

    onSubmit(formattedData)
  }

  return (
    <Dialog open={open} onOpenChange={onClose}>
      <DialogContent className="sm:max-w-[500px]">
        <DialogHeader>
          <DialogTitle>Adicionar Novo Veículo</DialogTitle>
        </DialogHeader>

        <form onSubmit={handleSubmit} className="space-y-4 mt-2">
          <div className="space-y-2">
            <Label htmlFor="plate">Placa</Label>
            <Input
              id="plate"
              name="plate"
              value={formData.plate}
              onChange={handleChange}
              placeholder="Ex: ABC1234"
              required
              maxLength={10}
            />
          </div>

          <div className="space-y-2">
            <Label htmlFor="model">Modelo</Label>
            <Input
              id="model"
              name="model"
              value={formData.model}
              onChange={handleChange}
              placeholder="Ex: Honda Civic"
              required
            />
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div className="space-y-2">
              <Label htmlFor="color">Cor</Label>
              <Input
                id="color"
                name="color"
                value={formData.color}
                onChange={handleChange}
                placeholder="Ex: Preto"
                required
              />
            </div>

            <div className="space-y-2">
              <Label htmlFor="year">Ano</Label>
              <Input
                id="year"
                name="year"
                type="number"
                value={formData.year}
                onChange={handleChange}
                placeholder="Ex: 2020"
                required
                min="1900"
                max={new Date().getFullYear() + 1}
              />
            </div>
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
            <Button type="submit" className="flex-1" disabled={isLoading}>
              {isLoading ? (
                <>
                  <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                  Salvando...
                </>
              ) : (
                "Salvar Veículo"
              )}
            </Button>
          </div>
        </form>
      </DialogContent>
    </Dialog>
  )
}