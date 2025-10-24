import { Calendar, Car, CheckCircle2, Clock } from "lucide-react"
import { StatsCard } from "./stats-card"

interface StatsGridProps {
  stats: {
    total: number
    active: number
    pending: number
    approved: number
  }
}

export function StatsGrid({ stats }: StatsGridProps) {
  return (
    <div className="grid gap-6 md:grid-cols-4">
      <StatsCard title="Total" value={stats.total} icon={Calendar} colorClass="blue" />
      <StatsCard title="Ativas" value={stats.active} icon={Car} colorClass="green" />
      <StatsCard title="Pendentes" value={stats.pending} icon={Clock} colorClass="amber" />
      <StatsCard title="Aprovadas" value={stats.approved} icon={CheckCircle2} colorClass="emerald" />
    </div>
  )
}