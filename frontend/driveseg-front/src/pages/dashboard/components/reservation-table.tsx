import { Badge } from "@/components/ui/badge"
import { Card, CardContent } from "@/components/ui/card"
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table"
import { formatDate, calculateDuration } from "@/utils/dashboard-utils"
import { Calendar, Car, User, Clock, AlertCircle, CheckCircle2, XCircle } from "lucide-react"

interface Reservation {
  id: string
  status: 'pending' | 'approved' | 'rejected'
  driver: string
  vehicle: string
  start_time: string
  end_time: string
  purpose?: string
  rejection_reason?: string
}

export function ReservationTable({ reservations }: { reservations: Reservation[] }) {
  const getStatusBadge = (status: string) => {
    const statusConfig = {
      pending: {
        icon: <AlertCircle className="h-3 w-3 mr-1" />,
        label: 'Pendente',
        className: 'bg-amber-100 text-amber-700 hover:bg-amber-200 border-amber-300'
      },
      approved: {
        icon: <CheckCircle2 className="h-3 w-3 mr-1" />,
        label: 'Aprovada',
        className: 'bg-green-100 text-green-700 hover:bg-green-200 border-green-300'
      },
      rejected: {
        icon: <XCircle className="h-3 w-3 mr-1" />,
        label: 'Rejeitada',
        className: 'bg-red-100 text-red-700 hover:bg-red-200 border-red-300'
      }
    }

    const config = statusConfig[status as keyof typeof statusConfig] || statusConfig.pending

    return (
      <Badge variant="outline" className={`flex items-center w-fit ${config.className}`}>
        {config.icon}
        {config.label}
      </Badge>
    )
  }

  const isPastReservation = (endTime: string) => {
    return new Date(endTime) < new Date()
  }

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
                <TableHead className="w-[130px]">Status</TableHead>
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
                <TableHead>Finalidade</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {reservations.map((reservation) => {
                const isPast = isPastReservation(reservation.end_time)
                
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
                    
                    <TableCell className="font-medium">
                      {reservation.vehicle}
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
                    
                    <TableCell>
                      {reservation.status === 'rejected' && reservation.rejection_reason ? (
                        <div className="space-y-1">
                          <p className="text-sm text-muted-foreground line-through">
                            {reservation.purpose || '-'}
                          </p>
                          <p className="text-xs text-red-600">
                            Motivo: {reservation.rejection_reason}
                          </p>
                        </div>
                      ) : (
                        <p className="text-sm text-muted-foreground">
                          {reservation.purpose || '-'}
                        </p>
                      )}
                    </TableCell>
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