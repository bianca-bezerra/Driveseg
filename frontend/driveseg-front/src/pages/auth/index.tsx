"use client"

import logo from '@/assets/icdfp-logo.png'
import { Spinner } from "@/components/spinner"
import { Button } from "@/components/ui/button"
import { Card, CardContent } from "@/components/ui/card"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { useAuth } from "@/contexts/useAuth"
import { loginSchema } from "@/schemas/login-schema"
import type { LoginRequest } from "@/types/auth-types"
import { zodResolver } from '@hookform/resolvers/zod'
import { Eye, EyeOff, Lock, User2 } from 'lucide-react'
import { useEffect, useState } from 'react'
import { useForm } from 'react-hook-form'
import { useNavigate } from 'react-router-dom'

export default function Login() {
  const [showPassword, setShowPassword] = useState(false)
  const navigate = useNavigate()

  const {
    handleSubmit,
    register,
    formState: { errors: formErrors },
  } = useForm<LoginRequest>({
    reValidateMode: 'onSubmit',
    resolver: zodResolver(loginSchema),
  })

  const { loginMutation, errorMessage, user } = useAuth()

  useEffect(() => {
    if (user) {
      navigate('/')
    }
  }, [user, navigate])

  const onSubmit = (data: LoginRequest) => {
    loginMutation.mutate(data)
  }

  return (
    <div className="w-screen h-screen bg-muted/40 relative overflow-hidden">
      <div className="w-full h-full flex items-center justify-center p-4">
        <Card className="w-full max-w-md rounded-md shadow-lg">
          <div className="flex justify-center pt-6 pb-4">
            <img
              src={logo}
              alt="Logo da Instituição"
              className="object-contain w-80"
            />
          </div>

          {loginMutation.isError && errorMessage && (
            <div className="mx-6 mb-4 p-3 text-red-700 bg-red-100 border border-red-300 rounded text-center text-sm">
              {errorMessage}
            </div>
          )}

          <CardContent>
            <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
              <div className="space-y-2">
                <Label>Usuário</Label>
                <div className="relative">
                  <User2 className="absolute left-3 top-1/2 -translate-y-1/2 h-[18px] w-[18px] text-gray-400" />
                  <Input
                    {...register("username")}
                    id="username"
                    type="text"
                    placeholder="Digite seu usuário"
                    className="pl-10"
                  />
                </div>
                {formErrors.username && (
                  <span className="text-red-600 font-montserrat_400 w-full px-1 text-sm">
                    {formErrors.username.message}
                  </span>
                )}

                <span className='w-full flex justify-end text-sm hover:underline text-blue-950 cursor-pointer'>
                  Esqueceu a senha?
                </span>
              </div>

              <div className="space-y-2">
                <div className="flex items-center justify-between">
                  <Label htmlFor="password">Senha</Label>
                </div>
                <div className="relative">
                  <Lock className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-gray-400" />
                  <Input
                    {...register("password")}
                    id="password"
                    type={showPassword ? "text" : "password"}
                    placeholder="Digite sua senha"
                    className="pl-10 pr-10"
                  />
                  <button
                    type="button"
                    onClick={() => setShowPassword(!showPassword)}
                    className="absolute right-3 top-1/2 -translate-y-1/2 text-gray-400 hover:text-gray-600 transition-colors"
                  >
                    {showPassword ? (
                      <EyeOff className="h-4 w-4" />
                    ) : (
                      <Eye className="h-4 w-4" />
                    )}
                  </button>
                </div>
                {formErrors.password && (
                  <span className="text-red-600 font-montserrat_400 w-full px-1 text-sm">
                    {formErrors.password.message}
                  </span>
                )}
              </div>

              <Button
                type="submit"
                className="w-full mt-5 font-bold bg-blue-900 hover:bg-blue-950"
                disabled={loginMutation.isPending}
              >
                {loginMutation.isPending ? <Spinner /> : "Entrar"}
              </Button>
            </form>
          </CardContent>
        </Card>
      </div>
    </div>
  )
}