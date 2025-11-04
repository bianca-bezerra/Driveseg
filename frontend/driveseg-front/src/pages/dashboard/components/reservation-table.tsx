import { Badge } from "@/components/ui/badge"
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table"
import { formatDate, calculateDuration } from "@/utils/dashboard-utils"
import { Calendar, Car, Clock, AlertCircle, CheckCircle2, XCircle, Loader } from "lucide-react"
import { ReservationActions } from "./reservation-actions"

import type { Reservation } from "@/types/reservation-types"
import { useUserRole } from "../hooks/useUserRole"

interface ReservationTableProps {
  reservations: Reservation[]
  onApprove?: (id: number) => void
  onReject?: (id: number, reason: string) => void
  onCancel?: (id: number) => void
  isActionLoading?: boolean
}

export function ReservationTable({
  reservations,
  onApprove,
  onReject,
  onCancel,
  isActionLoading
}: ReservationTableProps) {
  const { canApprove } = useUserRole()
  console.log('can apprve?', canApprove)

  const getStatusBadge = (reservationStatus: string) => {
    const statusConfig: Record<string, { icon: any; label: string; className: string }> = {
      pending: {
        icon: <AlertCircle className="h-3 w-3 mr-1" />,
        label: 'Aguardando Aprovação',
        className: 'bg-amber-100 text-amber-700 hover:bg-amber-200 border-amber-300'
      },
      approved: {
        icon: <CheckCircle2 className="h-3 w-3 mr-1" />,
        label: 'Aprovada',
        className: 'bg-green-100 text-green-700 hover:bg-green-200 border-green-300'
      },
      in_progress: {
        icon: <Loader className="h-3 w-3 mr-1" />,
        label: 'Em Andamento',
        className: 'bg-blue-100 text-blue-700 hover:bg-blue-200 border-blue-300'
      },
      completed: {
        icon: <CheckCircle2 className="h-3 w-3 mr-1" />,
        label: 'Concluída',
        className: 'bg-gray-100 text-gray-700 hover:bg-gray-200 border-gray-300'
      },
      cancelled: {
        icon: <XCircle className="h-3 w-3 mr-1" />,
        label: 'Cancelada',
        className: 'bg-red-100 text-red-700 hover:bg-red-200 border-red-300'
      }
    }

    const config = statusConfig[reservationStatus] || statusConfig.pending
    console.log('status atual',config)

    return (
      <Badge variant="outline" className={`flex items-center w-fit ${config.className}`}>
        {config.icon}
        {config.label}
      </Badge>
    )
  }

  const isPastReservation = (endTime: string): boolean => {
    return new Date(endTime) < new Date()
  }

  const showActions = canApprove && onApprove

  return (
    <div className="space-y-4">
      {reservations.length === 0 ? (
        <div className="text-center py-12">
          <Calendar className="mx-auto h-12 w-12 text-muted-foreground mb-4" />
          <p className="text-lg text-muted-foreground">Nenhuma reserva encontrada</p>
        </div>
      ) : (
        <div className="rounded-lg border overflow-hidden">
          <Table>
            <TableHeader>
              <TableRow className="bg-muted/50">
                <TableHead className="w-[180px]">Status</TableHead>
                {canApprove && (
                  <TableHead>
                    <div className="flex items-center gap-2">
                      <Car className="h-4 w-4" />
                      Motorista
                    </div>
                  </TableHead>
                )}
                <TableHead>
                  <div className="flex items-center gap-2">
                    <Car className="h-4 w-4" />
                    Veículo
                  </div>
                </TableHead>
                <TableHead>
                  <div className="flex items-center gap-2">
                    <Calendar className="h-4 w-4" />
                    Período
                  </div>
                </TableHead>
                <TableHead>
                  <div className="flex items-center gap-2">
                    <Clock className="h-4 w-4" />
                    Duração
                  </div>
                </TableHead>
                <TableHead>Destino</TableHead>
                <TableHead>Finalidade</TableHead>
                {showActions && <TableHead className="w-[60px]">Ações</TableHead>}
              </TableRow>
            </TableHeader>
            <TableBody>
              {reservations.map((reservation) => {
                const isPast = isPastReservation(reservation.end_time)
                const isActionable = !isPast &&
                  reservation.status !== 'cancelled' &&
                  reservation.status !== 'completed'

                return (
                  <TableRow
                    key={reservation.id}
                    className={isPast ? 'opacity-60' : ''}
                  >
                    <TableCell>
                      <div className="space-y-1">
                        {getStatusBadge(reservation.status)}
                        {isPast && reservation.status === 'approved' && (
                          <Badge variant="outline" className="text-xs">
                            Finalizada
                          </Badge>
                        )}
                      </div>
                    </TableCell>

                    {canApprove && (
                      <TableCell className="font-medium">
                        {reservation.driver_name}
                      </TableCell>
                    )}

                    <TableCell className="font-medium">
                      {reservation.vehicle_name}
                    </TableCell>

                    <TableCell>
                      <div className="space-y-1 text-sm">
                        <div className="flex items-center gap-2 text-muted-foreground">
                          <span className="font-medium text-foreground">Início:</span>
                          {formatDate(reservation.start_time)}
                        </div>
                        <div className="flex items-center gap-2 text-muted-foreground">
                          <span className="font-medium text-foreground">Fim:</span>
                          {formatDate(reservation.end_time)}
                        </div>
                      </div>
                    </TableCell>

                    <TableCell className="text-muted-foreground">
                      {calculateDuration(reservation.start_time, reservation.end_time)}
                    </TableCell>

                    <TableCell className="text-sm text-muted-foreground">
                      {reservation.destination || '-'}
                    </TableCell>

                    <TableCell>
                      {reservation.status === 'cancelled' && reservation.rejection_reason ? (
                        <div className="space-y-1">
                          <p className="text-sm text-muted-foreground line-through">
                            {reservation.purpose || '-'}
                          </p>
                          <p className="text-xs text-red-600 font-medium">
                            Motivo: {reservation.rejection_reason}
                          </p>
                        </div>
                      ) : (
                        <p className="text-sm text-muted-foreground">
                          {reservation.purpose || '-'}
                        </p>
                      )}
                    </TableCell>

                    {showActions && (
                      <TableCell>
                        {isActionable && (
                          <ReservationActions
                            reservationId={reservation.id}
                            reservationStatus={reservation.status}
                            vehicleName={reservation.vehicle_name} 
                            onApprove={onApprove}
                            onReject={onReject}
                            onCancel={onCancel}
                            isLoading={isActionLoading}
                          />
                        )}
                      </TableCell>
                    )}
                  </TableRow>
                )
              })}
            </TableBody>
          </Table>
        </div>
      )}
    </div>
  )
}