import { Skeleton } from "@/components/ui/skeleton"

export function DashboardLoading() {
  return (
    <div className="max-w-7xl mx-auto px-8 py-8 space-y-8">
      <Skeleton className="h-12 w-64" />
      <div className="grid gap-6 md:grid-cols-4">
        {[...Array(4)].map((_, i) => (
          <Skeleton key={i} className="h-32" />
        ))}
      </div>
      <Skeleton className="h-[500px] w-full" />
    </div>
  )
}