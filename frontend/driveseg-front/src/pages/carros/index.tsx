"use client"

import { Button } from "@/components/ui/button"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { getCar, postCar } from "@/routes/cars"
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query"
import { Car, Loader2, Plus } from "lucide-react"
import { useState } from "react"
import { toast } from "sonner"
import { CarForm } from "./components/cars-form"
import CarsTable from "./components/cars-table"

export default function Cars() {
  const queryClient = useQueryClient()
  const [open, setOpen] = useState(false)

  const { data: vehicles, isLoading, error } = useQuery({
    queryKey: ["vehicles"],
    queryFn: getCar,
  })

  const mutation = useMutation({
    mutationFn: postCar,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["vehicles"] })
      setOpen(false)
      toast.success("Veículo cadastrado com sucesso!", {
        description: "O veículo foi adicionado à frota.",
      })
    },
    onError: (error: any) => {
      console.error("Erro ao cadastrar veículo:", error)

      let errorMessage = "Ocorreu um erro ao cadastrar o veículo."

      if (error.response?.data) {
        const backendErrors = error.response.data
        if (typeof backendErrors === "string") {
          errorMessage = backendErrors
        } else if (typeof backendErrors === "object") {
          errorMessage = Object.values(backendErrors).flat().join(", ")
        }
      }

      toast.error("Erro ao cadastrar veículo", {
        description: errorMessage,
      })
    },
  })

  return (
    <div className="container mx-auto py-8 px-4 space-y-4">
      <div className="flex justify-between items-center">
        <h1 className="text-3xl font-bold flex items-center gap-2">
          Cadastro de veículos
        </h1>

        <Button onClick={() => setOpen(true)}>
          <Plus className="mr-2 h-4 w-4" />
          Novo Veículo
        </Button>
      </div>

      <Card>
        <CardHeader>
          <CardTitle className="text-2xl flex items-center gap-2">
            <Car className="h-6 w-6" /> Veículos
          </CardTitle>
          <CardDescription>Gerencie a frota de veículos da instituição</CardDescription>
        </CardHeader>

        <CardContent>
          {isLoading && (
            <div className="flex items-center justify-center py-8">
              <Loader2 className="h-8 w-8 animate-spin text-muted-foreground" />
            </div>
          )}

          {error && (
            <div className="text-center py-8 text-destructive">
              Erro ao carregar veículos. Tente novamente.
            </div>
          )}

          {vehicles && vehicles.length === 0 && (
            <div className="text-center py-8 text-muted-foreground">
              Nenhum veículo cadastrado.
            </div>
          )}

          {vehicles && vehicles.length > 0 && <CarsTable vehicles={vehicles} />}
        </CardContent>
      </Card>

      <CarForm
        open={open}
        onClose={() => setOpen(false)}
        onSubmit={(data) => mutation.mutate(data)}
        isLoading={mutation.isPending}
      />
    </div>
  )
}