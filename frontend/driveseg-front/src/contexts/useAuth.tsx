import { deleteTokens, getTokens, setToken } from "@/config/token-manager"
import { login, logout, me, register } from "@/routes/auth"
import type {
  LoginRequest,
  LoginResponse,
  LogoutResponse,
  RegisterRequest,
  RegisterResponse,
  User,
} from "@/types/auth-types"
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query"
import { createContext, useContext, useState, type ReactNode } from "react"
import { useNavigate } from "react-router-dom"

type AuthContextType = {
  user: User | null
  loading: boolean
  isAuthenticated: boolean
  loginMutation: ReturnType<typeof useMutation<LoginResponse, Error, LoginRequest>>
  logoutMutation: ReturnType<typeof useMutation<LogoutResponse, Error>>
  registerMutation: ReturnType<typeof useMutation<RegisterResponse, Error, RegisterRequest>>
  errorMessage: string
}

const AuthContext = createContext<AuthContextType | undefined>(undefined)

export const AuthProvider = ({ children }: { children: ReactNode }) => {
  const navigate = useNavigate()
  const queryClient = useQueryClient()
  const [loginErrorMessage, setLoginErrorMessage] = useState('')

  const { data: user, isLoading: loading } = useQuery<User | null>({
    queryKey: ['user'],
    queryFn: async () => {
      const tokens = getTokens()
      if (!tokens?.access) {
        return null
      }
      try {
        const userData = await me()
        return userData
      } catch (error) {
        console.error('Erro ao buscar usuário:', error)
        deleteTokens()
        return null
      }
    },
    staleTime: Infinity,
    gcTime: Infinity,
    retry: false,
    refetchOnWindowFocus: false,
    refetchOnMount: false,
  })

  const handleLoginError = (e: Error) => {
    deleteTokens()

    if ((e.message).includes('401') || (e.message).includes('400')) {
      setLoginErrorMessage('Usuário ou senha incorreto. Verifique suas informações e tente novamente!')
      return
    }
    setLoginErrorMessage('Ocorreu um erro no servidor! Tente novamente mais tarde.')
  }

  const loginMutation = useMutation<LoginResponse, Error, LoginRequest>({
    mutationFn: login,
    onError: handleLoginError,
    onSuccess: (data) => {
      setToken({ access: data.access, refresh: data.refresh })
      setLoginErrorMessage('')

      queryClient.invalidateQueries({ queryKey: ['user'] })
      navigate('/')
    }
  })

  const registerMutation = useMutation<RegisterResponse, Error, RegisterRequest>({
    mutationFn: register
  })

  const logoutMutation = useMutation({
    mutationFn: logout,
    onSuccess: () => {
      deleteTokens()
      queryClient.setQueryData(['user'], null)
      navigate('/login')
    },
    onError: () => {
      deleteTokens()
      queryClient.setQueryData(['user'], null)
      navigate('/login')
    }
  })

  return (
    <AuthContext.Provider
      value={{
        user: user ?? null,
        loading,
        isAuthenticated: !!user,
        loginMutation,
        logoutMutation,
        registerMutation,
        errorMessage: loginErrorMessage,
      }
      }
    >
      {children}
    </AuthContext.Provider>
  )
}

export const useAuth = () => {
  const context = useContext(AuthContext)
  if (!context) throw new Error("useAuth must be used within AuthProvider")
  return context
}