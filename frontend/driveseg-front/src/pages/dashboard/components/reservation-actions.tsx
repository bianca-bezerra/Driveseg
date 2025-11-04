import { Button } from "@/components/ui/button"
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu"
import { CheckCircle2, Loader2, MoreVertical, XCircle } from "lucide-react"
import { useState } from "react"

import type { ReservationStatus } from "@/types/reservation-types"
import { ApproveDialog, RejectDialog } from "./reservations-dialogs"

interface ReservationActionsProps {
  reservationId: number
  reservationStatus: ReservationStatus
  vehicleName?: string
  onApprove?: (id: number) => void
  onReject?: (id: number, reason: string) => void
  onCancel?: (id: number) => void
  isLoading?: boolean
}

export function ReservationActions({
  reservationId,
  reservationStatus,
  vehicleName,
  onApprove,
  onReject,
  onCancel,
  isLoading,
}: ReservationActionsProps) {
  const [approveOpen, setApproveOpen] = useState(false)
  const [rejectOpen, setRejectOpen] = useState(false)
  const [cancelOpen, setCancelOpen] = useState(false)

  const handleApprove = () => {
    onApprove?.(reservationId)
    setApproveOpen(false)
  }

  const handleReject = (reason: string) => {
    onReject?.(reservationId, reason)
    setRejectOpen(false)
  }

  console.log('como eh?',reservationStatus)

  if (reservationStatus === "approved") {
    return <CheckCircle2 className="text-green-600" />;
  }
  if (reservationStatus === "cancelled") {
    return <XCircle className="text-red-600" />;
  }
  return (
    <>
      <DropdownMenu>
        <DropdownMenuTrigger asChild>
          <Button variant="ghost" size="sm" disabled={isLoading}>
            {isLoading ? (
              <Loader2 className="h-4 w-4 animate-spin" />
            ) : (
              <MoreVertical className="h-4 w-4" />
            )}
          </Button>
        </DropdownMenuTrigger>
        <DropdownMenuContent align="end">
          {reservationStatus === 'pending' && (
            <>
              <DropdownMenuItem
                onClick={() => setApproveOpen(true)}
                className="text-green-600 focus:text-green-600 cursor-pointer"
              >
                <CheckCircle2 className="mr-2 h-4 w-4" />
                Aprovar
              </DropdownMenuItem>
              <DropdownMenuItem
                onClick={() => setRejectOpen(true)}
                className="text-red-600 focus:text-red-600 cursor-pointer"
              >
                <XCircle className="mr-2 h-4 w-4" />
                Rejeitar
              </DropdownMenuItem>
            </>
          )}

        </DropdownMenuContent>
      </DropdownMenu>

      <ApproveDialog
        open={approveOpen}
        onOpenChange={setApproveOpen}
        onConfirm={handleApprove}
        vehicleName={vehicleName}
      />

      <RejectDialog
        open={rejectOpen}
        onOpenChange={setRejectOpen}
        onConfirm={handleReject}
        vehicleName={vehicleName}
      />


    </>
  )
}