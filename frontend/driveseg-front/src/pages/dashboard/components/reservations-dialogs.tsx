import { useState } from "react"
import {
  AlertDialog,
  AlertDialogAction,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogTitle,
} from "@/components/ui/alert-dialog"
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog"
import { Button } from "@/components/ui/button"
import { Textarea } from "@/components/ui/textarea"
import { Label } from "@/components/ui/label"
import { CheckCircle2, XCircle, AlertTriangle } from "lucide-react"

interface ApproveDialogProps {
  open: boolean
  onOpenChange: (open: boolean) => void
  onConfirm: () => void
  vehicleName?: string
}

export function ApproveDialog({ open, onOpenChange, onConfirm, vehicleName }: ApproveDialogProps) {
  return (
    <AlertDialog open={open} onOpenChange={onOpenChange}>
      <AlertDialogContent className="max-w-md">
        <AlertDialogHeader>
          <div className="flex items-center gap-3 mb-2">
            <div className="flex h-12 w-12 items-center justify-center rounded-full bg-green-100">
              <CheckCircle2 className="h-6 w-6 text-green-600" />
            </div>
            <AlertDialogTitle className="text-xl">Aprovar Reserva</AlertDialogTitle>
          </div>
          <AlertDialogDescription className="text-base pt-2">
            Você tem certeza que deseja <span className="font-semibold text-foreground">aprovar</span> esta reserva
            {vehicleName && (
              <span className="block mt-2 text-sm bg-muted p-2 rounded">
                Veículo: <span className="font-medium">{vehicleName}</span>
              </span>
            )}
            ?
          </AlertDialogDescription>
        </AlertDialogHeader>
        <AlertDialogFooter>
          <AlertDialogCancel>Cancelar</AlertDialogCancel>
          <AlertDialogAction
            onClick={onConfirm}
            className="bg-green-600 hover:bg-green-700 focus:ring-green-600"
          >
            Sim, Aprovar
          </AlertDialogAction>
        </AlertDialogFooter>
      </AlertDialogContent>
    </AlertDialog>
  )
}

interface RejectDialogProps {
  open: boolean
  onOpenChange: (open: boolean) => void
  onConfirm: (reason: string) => void
  vehicleName?: string
}

export function RejectDialog({ open, onOpenChange, onConfirm, vehicleName }: RejectDialogProps) {
  const [reason, setReason] = useState("")
  const [error, setError] = useState("")

  const handleConfirm = () => {
    if (!reason.trim()) {
      setError("O motivo da rejeição é obrigatório")
      return
    }
    onConfirm(reason.trim())
    setReason("")
    setError("")
    onOpenChange(false)
  }

  const handleCancel = () => {
    setReason("")
    setError("")
    onOpenChange(false)
  }

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="max-w-md">
        <DialogHeader>
          <div className="flex items-center gap-3 mb-2">
            <div className="flex h-12 w-12 items-center justify-center rounded-full bg-red-100">
              <XCircle className="h-6 w-6 text-red-600" />
            </div>
            <DialogTitle className="text-xl">Rejeitar Reserva</DialogTitle>
          </div>
          <DialogDescription className="text-base pt-2">
            Informe o motivo da rejeição desta reserva
            {vehicleName && (
              <span className="block mt-2 text-sm bg-muted p-2 rounded">
                Veículo: <span className="font-medium">{vehicleName}</span>
              </span>
            )}
          </DialogDescription>
        </DialogHeader>

        <div className="space-y-2 py-4">
          <Label htmlFor="reason" className="text-base">
            Motivo da rejeição <span className="text-red-500">*</span>
          </Label>
          <Textarea
            id="reason"
            placeholder="Ex: Veículo não disponível nesta data, necessário realizar manutenção, etc."
            value={reason}
            onChange={(e) => {
              setReason(e.target.value)
              setError("")
            }}
            className={`min-h-[100px] resize-none ${error ? "border-red-500 focus-visible:ring-red-500" : ""}`}
          />
          {error && (
            <p className="text-sm text-red-500 flex items-center gap-1">
              <AlertTriangle className="h-3 w-3" />
              {error}
            </p>
          )}
        </div>

        <DialogFooter>
          <Button variant="outline" onClick={handleCancel}>
            Cancelar
          </Button>
          <Button
            onClick={handleConfirm}
            className="bg-red-600 hover:bg-red-700 focus:ring-red-600"
          >
            Rejeitar Reserva
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}

interface CancelDialogProps {
  open: boolean
  onOpenChange: (open: boolean) => void
  onConfirm: () => void
  vehicleName?: string
}

export function CancelDialog({ open, onOpenChange, onConfirm, vehicleName }: CancelDialogProps) {
  return (
    <AlertDialog open={open} onOpenChange={onOpenChange}>
      <AlertDialogContent className="max-w-md">
        <AlertDialogHeader>
          <div className="flex items-center gap-3 mb-2">
            <div className="flex h-12 w-12 items-center justify-center rounded-full bg-orange-100">
              <AlertTriangle className="h-6 w-6 text-orange-600" />
            </div>
            <AlertDialogTitle className="text-xl">Cancelar Reserva</AlertDialogTitle>
          </div>
          <AlertDialogDescription className="text-base pt-2">
            Você tem certeza que deseja <span className="font-semibold text-foreground">cancelar</span> esta reserva aprovada
            {vehicleName && (
              <span className="block mt-2 text-sm bg-muted p-2 rounded">
                Veículo: <span className="font-medium">{vehicleName}</span>
              </span>
            )}
            ?
          </AlertDialogDescription>
        </AlertDialogHeader>
        <AlertDialogFooter>
          <AlertDialogCancel>Voltar</AlertDialogCancel>
          <AlertDialogAction
            onClick={onConfirm}
            className="bg-orange-600 hover:bg-orange-700 focus:ring-orange-600"
          >
            Sim, Cancelar
          </AlertDialogAction>
        </AlertDialogFooter>
      </AlertDialogContent>
    </AlertDialog>
  )
}