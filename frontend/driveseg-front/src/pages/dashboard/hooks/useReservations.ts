import {
  approveReservation,
  cancelReservation,
  getReservations,
  postReservation,
  rejectReservation
} from "@/routes/reservations"
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query"
import { useMemo } from "react"
import { toast } from "sonner"
import { useUserRole } from "./useUserRole"

import { useAuth } from "@/contexts/useAuth"
import type { Reservation, ReservationStats } from "@/types/reservation-types"

export function useReservations() {
  const queryClient = useQueryClient()
  const { canApprove } = useUserRole()
  const { user } = useAuth()

  const {
    data: allReservations = [],
    isLoading,
    error,
  } = useQuery<Reservation[]>({
    queryKey: ["reservations"],
    queryFn: getReservations,
    staleTime: 0,
  })

  console.log('atualizou as resevrations', allReservations)

  const reservations = useMemo(() => {
    if (canApprove) {
      return allReservations
    }
    return allReservations.filter((r) => r.driver_id === user?.id)
  }, [allReservations, canApprove, user])

  const stats = useMemo<ReservationStats>(() => {
    const total = reservations.length
    const approved = reservations.filter((r) => r.status === 'approved').length
    const pending = reservations.filter((r) => r.status === 'pending').length

    const today = new Date()
    today.setHours(0, 0, 0, 0)

    const active = reservations.filter((r) =>
      r.status === 'in_progress'
    ).length

    return { total, approved, pending, active }
  }, [reservations])


  const createReservation = useMutation({
    mutationFn: postReservation,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["reservations"] })
      toast.success(canApprove ? "Reserva criada com sucesso!" : "Solicitação enviada com sucesso!")
    },
    onError: (error: any) => {
      let errorMessage = "Erro ao criar reserva."
      if (error.response?.data) {
        const backendErrors = error.response.data
        if (typeof backendErrors === "string") {
          errorMessage = backendErrors
        } else if (typeof backendErrors === "object") {
          errorMessage = Object.values(backendErrors).flat().join(", ")
        }
      }
      toast.error(errorMessage)
    },
  })

  const approve = useMutation({
    mutationFn: approveReservation,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["reservations"] })
      toast.success("Reserva aprovada com sucesso!")
    },
    onError: () => {
      toast.error("Erro ao aprovar reserva")
    },
  })

  const reject = useMutation({
    mutationFn: ({ id, reason }: { id: number, reason: string }) =>
      rejectReservation(id, reason),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["reservations"] })
      toast.success("Reserva rejeitada")
    },
    onError: () => {
      toast.error("Erro ao rejeitar reserva")
    },
  })



  const cancel = useMutation({
    mutationFn: ({ id }: { id: number }) =>
      cancelReservation(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["reservations"] })
      toast.success("Reserva cancelada")
    },
    onError: () => {
      toast.error("Erro ao cancelar reserva")
    },
  })

  return {
    reservations,
    stats,
    isLoading,
    error,
    createReservation,
    approve,
    reject,
    cancel
  }
}