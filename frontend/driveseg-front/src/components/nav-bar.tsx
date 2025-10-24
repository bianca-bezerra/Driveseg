"use client"

import logo from '@/assets/logo-preta.png'
import type { LogoutResponse, User as UserType } from '@/types/auth-types'
import type { UseMutationResult } from '@tanstack/react-query'
import { Calendar, Car } from "lucide-react"
import AvatarMenu from './avatar-menu'
import { Button } from "./ui/button"

interface NavbarProps {
  isScrolled: boolean
  user: UserType
  initials: string
  logout: UseMutationResult<LogoutResponse, Error, void, unknown>
}

export default function Navbar({ isScrolled, user, initials, logout }: NavbarProps) {
  return (
    <nav
      className={`fixed top-0 left-0 right-0 z-50 backdrop-blur-md shadow-sm transition-all duration-300 ${isScrolled ? "h-16" : "h-24"
        }`}
    >
      <div
        className={`flex items-center justify-between px-6 max-w-none transition-all duration-300 ${isScrolled ? "h-16" : "h-24"
          }`}
      >
        <a href="/" className="flex items-center gap-3 font-semibold text-lg">
          <img
            src={logo}
            alt="Logo da Instituição"
            className={`object-contain transition-all duration-300 ${isScrolled ? "h-14" : "h-24"
              }`}
          />
        </a>

        <div className="flex items-center gap-4">
          <div className="hidden md:flex items-center gap-2">
            <Button
              variant="ghost"
              asChild

            >
              <a href="/" className="flex items-center gap-2">
                <Calendar className="h-4 w-4" />
                Reservas
              </a>
            </Button>
            <Button
              variant="ghost"
              asChild

            >
              <a href="/carros" className="flex items-center gap-2">
                <Car className="h-4 w-4" />
                Veículos
              </a>
            </Button>
          </div>

          <AvatarMenu initials={initials} isScrolled={isScrolled} logout={logout} user={user} />
        </div>
      </div>
    </nav>
  )
}