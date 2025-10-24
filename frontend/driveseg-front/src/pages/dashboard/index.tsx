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

export default function Dashboard() {
  const [open, setOpen] = useState(false)
  const { reservations, stats, isLoading, error, createReservation } = useReservations()

  if (isLoading) return <DashboardLoading />
  if (error) return <DashboardError />

  return (
    <div className="max-w-7xl mx-auto px-8 py-8 space-y-8">
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-4xl font-semibold tracking-tight">Reservas</h1>
          <p className="text-sm text-muted-foreground mt-1">Gerencie suas reservas</p>
        </div>
        <Button onClick={() => setOpen(true)} size="lg" className="shadow-sm hover:bg-blue-950 bg-blue-900 hover:text-white">
          <Plus className="mr-2 h-4 w-4" />
          Nova Reserva
        </Button>
      </div>

      <StatsGrid stats={stats} />

      {reservations.length === 0 ? (
        <EmptyState onCreateClick={() => setOpen(true)} />
      ) : (
        <Card>
          <CardContent className="p-6">
            <ReservationTable reservations={reservations} />
          </CardContent>
        </Card>
      )}

      <ReservationForm
        open={open}
        onClose={() => setOpen(false)}
        onSubmit={(data) => {
          createReservation.mutate(data)
          setOpen(false)
        }}
        isLoading={createReservation.isPending}
      />
    </div>
  )
}