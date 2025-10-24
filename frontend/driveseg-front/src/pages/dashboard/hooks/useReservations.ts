import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query"
import { getReservations, postReservation } from "@/routes/reservations"
import { toast } from "sonner"
import { useMemo } from "react"

export function useReservations() {
  const queryClient = useQueryClient()

  const {
    data: reservations = [],
    isLoading,
    error,
  } = useQuery({
    queryKey: ["reservations"],
    queryFn: getReservations,
  })

  const stats = useMemo(() => {
    const total = reservations.length
    const approved = reservations.filter((r: any) => r.status === 'approved').length
    const pending = reservations.filter((r: any) => r.status === 'pending').length
    const active = reservations.filter((r: any) => {
      const today = new Date()
      const startDate = new Date(r.start_date)
      const endDate = new Date(r.end_date)
      return startDate <= today && endDate >= today
    }).length

    return { total, approved, pending, active }
  }, [reservations])

  const createReservation = useMutation({
    mutationFn: postReservation,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["reservations"] })
      toast.success("Reserva criada com sucesso!")
    },
    onError: () => {
      let errorMessage = "Erro ao criar reserva."
      toast.error(errorMessage)
    },
  })

  return {
    reservations,
    stats,
    isLoading,
    error,
    createReservation,
  }
}