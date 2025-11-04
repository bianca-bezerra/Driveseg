
import { useAuth } from "@/contexts/useAuth"
import { useMemo } from "react"

export type UserRole = 'motorista' | 'coordenador' | 'admin'

export function useUserRole() {
  const { user } = useAuth()

  const role = useMemo(() => {
    if (!user) return null

    if (user.is_staff) return 'admin'

    return user.profile?.role as UserRole || 'motorista'
  }, [user])

  const isCoordinator = role === 'coordenador' || role === 'admin'
  const isAdmin = role === 'admin'
  const isDriver = role === 'motorista'

  return {
    role,
    isCoordinator,
    isAdmin,
    isDriver,
    canApprove: isCoordinator,
    canReject: isCoordinator,
    canCancel: isCoordinator,
  }
}