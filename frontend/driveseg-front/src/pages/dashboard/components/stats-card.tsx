import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { type LucideIcon } from "lucide-react"

interface StatsCardProps {
  title: string
  value: number
  icon: LucideIcon
  colorClass: string
}

export function StatsCard({ title, value, icon: Icon, colorClass }: StatsCardProps) {
  return (
    <Card className={`border-${colorClass}-100 bg-${colorClass}-50/50 hover:shadow-md transition-shadow`}>
      <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-3">
        <CardTitle className="text-sm font-medium">{title}</CardTitle>
        <div className={`h-8 w-8 rounded-full bg-${colorClass}-100 flex items-center justify-center`}>
          <Icon className={`h-4 w-4 text-${colorClass}-600`} />
        </div>
      </CardHeader>
      <CardContent>
        <div className={`text-3xl font-bold text-${colorClass}-600`}>{value}</div>
      </CardContent>
    </Card>
  )
}