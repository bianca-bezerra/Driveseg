import { Card, CardContent } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Calendar, Plus } from "lucide-react"

interface EmptyStateProps {
  onCreateClick: () => void
}

export function EmptyState({ onCreateClick }: EmptyStateProps) {
  return (
    <Card className="border-dashed">
      <CardContent className="flex flex-col items-center justify-center py-16">
        <div className="h-16 w-16 rounded-full bg-muted flex items-center justify-center mb-4">
          <Calendar className="h-8 w-8 text-muted-foreground" />
        </div>
        <h3 className="font-semibold text-lg mb-2">Nenhuma reserva</h3>
        <p className="text-sm text-muted-foreground mb-6">Comece criando sua primeira reserva</p>
        <Button onClick={onCreateClick}>
          <Plus className="mr-2 h-4 w-4" />
          Criar reserva
        </Button>
      </CardContent>
    </Card>
  )
}