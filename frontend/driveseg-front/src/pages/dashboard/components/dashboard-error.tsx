import { Card, CardContent } from "@/components/ui/card"
import { Button } from "@/components/ui/button"

export function DashboardError() {
  return (
    <div className="max-w-7xl mx-auto px-8 py-8">
      <Card className="border-red-200 bg-red-50">
        <CardContent className="py-12 text-center">
          <p className="text-red-600 mb-4">Erro ao carregar reservas</p>
          <Button onClick={() => window.location.reload()} variant="outline">
            Tentar novamente
          </Button>
        </CardContent>
      </Card>
    </div>
  )
}