"use client"

import { Card, CardContent } from "@/components/ui/card"
import { useState } from "react"
import { ReservationForm } from "./components/reservation-form"
import { ReservationTable } from "./components/reservation-table"
import { EmptyState } from "./components/empty-state"
import { StatsGrid } from "./components/stats-grid"
import { Button } from "@/components/ui/button"
import { Plus } from "lucide-react"
import { DashboardError } from "./components/dashboard-error"
import { DashboardLoading } from "./components/dashboard-loading"
import { useReservations } from "./hooks/useReservations"
import { useUserRole } from "./hooks/useUserRole"


export default function Dashboard() {
  const [open, setOpen] = useState(false)
  const { canApprove } = useUserRole()
  const {
    reservations,
    stats,
    isLoading,
    error,
    createReservation,
    approve,
    reject
  } = useReservations()

  const isActionLoading = approve.isPending || reject.isPending

  if (isLoading) return <DashboardLoading />
  if (error) return <DashboardError />

  return (
    <div className="max-w-7xl mx-auto px-8 py-8 space-y-8">
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-4xl font-semibold tracking-tight">
            {canApprove ? "Gerenciar Reservas" : "Minhas Reservas"}
          </h1>
          <p className="text-sm text-muted-foreground mt-1">
            {canApprove
              ? "Visualize e gerencie todas as solicitações de reservas"
              : "Solicite e acompanhe suas reservas"}
          </p>
        </div>
        <Button
          onClick={() => setOpen(true)}
          size="lg"
          className="shadow-sm hover:bg-blue-950 bg-blue-900 hover:text-white"
        >
          <Plus className="mr-2 h-4 w-4" />
          {canApprove ? "Nova Reserva" : "Solicitar Reserva"}
        </Button>
      </div>

      {canApprove && <StatsGrid stats={stats} />}

      {!canApprove && (
        <div className="grid gap-6 md:grid-cols-3">
          <Card className="border-blue-100 bg-blue-50/50 hover:shadow-md transition-shadow">
            <CardContent className="pt-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm font-medium text-muted-foreground">Total</p>
                  <p className="text-3xl font-bold text-blue-600">{stats.total}</p>
                </div>
              </div>
            </CardContent>
          </Card>

          <Card className="border-amber-100 bg-amber-50/50 hover:shadow-md transition-shadow">
            <CardContent className="pt-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm font-medium text-muted-foreground">Pendentes</p>
                  <p className="text-3xl font-bold text-amber-600">{stats.pending}</p>
                </div>
              </div>
            </CardContent>
          </Card>

          <Card className="border-green-100 bg-green-50/50 hover:shadow-md transition-shadow">
            <CardContent className="pt-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm font-medium text-muted-foreground">Aprovadas</p>
                  <p className="text-3xl font-bold text-green-600">{stats.approved}</p>
                </div>
              </div>
            </CardContent>
          </Card>
        </div>
      )}

      {reservations.length === 0 ? (
        <EmptyState onCreateClick={() => setOpen(true)} />
      ) : (
        <Card>
          <CardContent className="p-6">
            <ReservationTable
              reservations={reservations}
              onApprove={canApprove ? (id) => approve.mutate(id) : undefined}
              onReject={canApprove ? (id, reason) => reject.mutate({ id, reason }) : undefined}
              isActionLoading={isActionLoading}
            />
          </CardContent>
        </Card>
      )}

      <ReservationForm
        open={open}
        onClose={() => setOpen(false)}
        reservationCreationMutation={createReservation}
        isLoading={createReservation.isPending}
      />
    </div>
  )
}