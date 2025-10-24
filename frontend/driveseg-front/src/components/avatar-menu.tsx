import type { LogoutResponse, User as UserType } from "@/types/auth-types"
import type { UseMutationResult } from "@tanstack/react-query"
import { LogOut, Settings, User } from "lucide-react"
import { Avatar, AvatarFallback, AvatarImage } from "./ui/avatar"
import { Button } from "./ui/button"
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from "./ui/dropdown-menu"

interface AvatarMenuProps {
  isScrolled: boolean
  user: UserType
  initials: string
  logout: UseMutationResult<LogoutResponse, Error, void, unknown>
}

export default function AvatarMenu({ initials, isScrolled, logout, user }: AvatarMenuProps) {
  return (
    <DropdownMenu>
      <DropdownMenuTrigger asChild>
        <Button
          variant="ghost"
          className={`relative rounded-full hover:bg-white/20 transition-all duration-300 ${isScrolled ? "h-10 w-10" : "h-12 w-12"
            }`}
        >
          <Avatar
            className={`ring-2 transition-all duration-300 ${isScrolled ? "h-10 w-10" : "h-12 w-12"
              }`}
          >
            <AvatarImage src="/diverse-user-avatars.png" alt="User" />
            <AvatarFallback className=" font-semibold">
              {initials}
            </AvatarFallback>
          </Avatar>
        </Button>
      </DropdownMenuTrigger>
      <DropdownMenuContent className="w-56" align="end" forceMount>
        <DropdownMenuLabel className="font-normal">
          <div className="flex flex-col gap-1">
            <p className="text-sm font-medium leading-none">{user?.full_name}</p>
            <p className="text-xs leading-none text-muted-foreground">
              {user?.email}
            </p>
          </div>
        </DropdownMenuLabel>
        <DropdownMenuSeparator />
        <DropdownMenuItem>
          <User className="mr-2 h-4 w-4" />
          <span>Perfil</span>
        </DropdownMenuItem>
        <DropdownMenuItem>
          <Settings className="mr-2 h-4 w-4" />
          <span>Configurações</span>
        </DropdownMenuItem>
        <DropdownMenuSeparator />
        <DropdownMenuItem onClick={() => logout.mutate()} className="text-destructive focus:text-destructive">
          <LogOut className="mr-2 h-4 w-4 text-red-600" />
          <span>Sair</span>
        </DropdownMenuItem>
      </DropdownMenuContent>
    </DropdownMenu>
  )
}